from djoser import email

class CustomActivationEmail(email.ActivationEmail):
    template_name = "djoser/email/activation.html"

    def get_context_data(self):
        context = super().get_context_data()
        context["frontend_url"] = "http://localhost:5173"  # your frontend base URL
        return context
