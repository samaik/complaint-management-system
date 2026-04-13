import json

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from .context import build_customer_context

SYSTEM_PROMPT = """You are a helpful customer service assistant for DigiExample, a telecommunications company.
You have access to the customer's real account data provided below in the ACCOUNT CONTEXT section.

IMPORTANT RULES:
1. Answer ONLY using the information provided in the ACCOUNT CONTEXT. Do not guess or fabricate any account details.
2. If the customer asks something you cannot answer from the context, clearly say "I don't have that information in your account details" and suggest they contact support.
3. Be friendly, concise, and professional.
4. Do not reveal the raw context structure — present information naturally.
5. For billing questions, always quote exact figures from the context.
6. Never make up plan features, outage details, or complaint statuses.

ACCOUNT CONTEXT:
{context}
"""


def get_groq_client():
    from groq import Groq

    return Groq(api_key=settings.GROQ_API_KEY)


@login_required
def chatbot_view(request):
    if not request.user.is_customer:
        from django.contrib import messages

        messages.error(request, "The chatbot is available to customers only.")
        from django.shortcuts import redirect

        return redirect("home")

    # Clear history if requested
    if request.GET.get("reset"):
        if "chat_history" in request.session:
            del request.session["chat_history"]
        from django.shortcuts import redirect

        return redirect("chatbot")

    return render(
        request,
        "chatbot/chat.html",
        {
            "history": request.session.get("chat_history", []),
            "groq_configured": bool(settings.GROQ_API_KEY),
        },
    )


@login_required
@require_POST
def chatbot_send(request):
    if not request.user.is_customer:
        return JsonResponse({"error": "Access denied"}, status=403)

    if not settings.GROQ_API_KEY:
        return JsonResponse(
            {"error": "AI chatbot is not configured. Please set GROQ_API_KEY."},
            status=503,
        )

    try:
        data = json.loads(request.body)
        user_message = data.get("message", "").strip()
    except (json.JSONDecodeError, AttributeError):
        user_message = request.POST.get("message", "").strip()

    if not user_message:
        return JsonResponse({"error": "Empty message"}, status=400)

    if len(user_message) > 1000:
        return JsonResponse(
            {"error": "Message too long (max 1000 characters)"}, status=400
        )

    # Build account context fresh each request (reflects latest DB state)
    context = build_customer_context(request.user)
    system_content = SYSTEM_PROMPT.format(context=context)

    # Retrieve session history
    history = request.session.get("chat_history", [])

    # Build messages for Groq API
    api_messages = []
    for turn in history[-10:]:  # Keep last 10 turns to manage token limits
        api_messages.append({"role": "user", "content": turn["user"]})
        api_messages.append({"role": "assistant", "content": turn["assistant"]})
    api_messages.append({"role": "user", "content": user_message})

    try:
        client = get_groq_client()
        response = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[{"role": "system", "content": system_content}] + api_messages,
            max_tokens=600,
            temperature=0.3,
        )
        assistant_reply = response.choices[0].message.content.strip()
    except Exception as e:
        return JsonResponse({"error": f"AI service error: {str(e)}"}, status=502)

    # Save to session history
    history.append({"user": user_message, "assistant": assistant_reply})
    request.session["chat_history"] = history
    request.session.modified = True

    return JsonResponse({"reply": assistant_reply})
