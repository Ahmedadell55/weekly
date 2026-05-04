from schemas import PHQ9, GAD7, MentalHealthInput, MentalHealthOutput


# ==============================
# Emergency Contacts (ثابتة)
# ==============================
EMERGENCY_CONTACTS = {
    "hotline":              "123",
    "mental_health_support": "16328",
}


class MentalHealthModel:

    # ------------------------------
    # PHQ-9 — بدون suicidal_thoughts
    # ------------------------------
    def score_phq9(self, phq: PHQ9) -> int:
        data = phq.model_dump()
        data.pop("suicidal_thoughts")   # مستقلة — مش جزء من الـ score
        return sum(data.values())

    def phq9_severity(self, score: int) -> str:
        if score <= 4:    return "Minimal"
        elif score <= 9:  return "Mild"
        elif score <= 14: return "Moderate"
        elif score <= 19: return "Moderately Severe"
        else:             return "Severe"

    # ------------------------------
    # GAD-7
    # ------------------------------
    def score_gad7(self, gad: GAD7) -> int:
        return sum(gad.model_dump().values())

    def gad7_severity(self, score: int) -> str:
        if score <= 4:    return "Minimal"
        elif score <= 9:  return "Mild"
        elif score <= 14: return "Moderate"
        else:             return "Severe"

    # ------------------------------
    # Critical Message — أول حاجة في الـ response
    # ------------------------------
    def get_critical_message(self, phq: PHQ9) -> str:
        if phq.suicidal_thoughts:
            return (
                "🚨 تحذير عاجل: وجود أفكار انتحارية — حتى لو بسيطة — "
                "يُعدّ إشارة خطيرة تستوجب تدخلاً فورياً.\n\n"
                "أنت لست وحدك. المساعدة متاحة الآن:\n"
                f"📞 الطوارئ: {EMERGENCY_CONTACTS['hotline']}\n"
                f"📞 دعم الصحة النفسية: {EMERGENCY_CONTACTS['mental_health_support']}\n\n"
                "خطوات فورية:\n"
                "• لا تبق وحدك — ابقَ مع شخص تثق فيه\n"
                "• ابتعد عن أي أدوات يمكن إيذاء النفس بها\n"
                "• اذهب لأقرب طوارئ مستشفى إذا تصاعدت الأفكار"
            )
        return "✅ لا يوجد خطر فوري. استمر في الاهتمام بصحتك النفسية."

    # ------------------------------
    # Alerts
    # ------------------------------
    def generate_alerts(
        self, phq: PHQ9, phq_score: int, gad_score: int
    ) -> tuple[list[str], bool]:

        alerts: list[str] = []
        emergency = False

        if phq.suicidal_thoughts:
            alerts.append("🚨 Suicide risk detected – Immediate help required")
            emergency = True

        if phq_score >= 20:
            alerts.append("🚨 Severe depression detected")
            emergency = True
        elif phq_score >= 15:
            alerts.append("⚠️ Moderately severe depression detected")

        if gad_score >= 15:
            alerts.append("⚠️ Severe anxiety detected")

        return alerts, emergency

    # ------------------------------
    # Advice
    # ------------------------------
    def depression_advice(self, severity: str) -> list[str]:
        tips = {
            "Minimal": [
                "Maintain healthy sleep (7–9 hours)",
                "Stay physically active",
                "Keep social connections",
            ],
            "Mild": [
                "Light daily exercise (20–30 min)",
                "Reduce caffeine and social media",
                "Mood journaling",
            ],
            "Moderate": [
                "Consider therapy or counseling",
                "Create structured daily routine",
                "Mindfulness practice (10 min/day)",
            ],
            "Moderately Severe": [
                "Professional therapy (CBT recommended)",
                "Talk to trusted people",
                "Avoid isolation and major decisions",
            ],
            "Severe": [
                "Seek immediate professional help",
                "Do not stay alone",
                "Contact crisis hotline: 123",
            ],
        }
        return tips.get(severity, [])

    def anxiety_advice(self, severity: str) -> list[str]:
        tips = {
            "Minimal": [
                "Deep breathing exercises daily",
                "Regular sleep schedule",
            ],
            "Mild": [
                "Reduce caffeine intake",
                "Relaxation techniques",
                "Identify overthinking triggers",
            ],
            "Moderate": [
                "CBT techniques",
                "Daily physical activity",
                "Limit stressful environments",
            ],
            "Severe": [
                "Professional therapy strongly recommended",
                "Grounding techniques (5-4-3-2-1)",
                "Medical consultation",
            ],
        }
        return tips.get(severity, [])

    # ------------------------------
    # Predict
    # ------------------------------
    def predict(self, data: MentalHealthInput) -> MentalHealthOutput:

        # 1. Critical message — أول حاجة
        critical_message = self.get_critical_message(data.phq9)

        # 2. Scores
        phq_score    = self.score_phq9(data.phq9)
        gad_score    = self.score_gad7(data.gad7)
        phq_severity = self.phq9_severity(phq_score)
        gad_severity = self.gad7_severity(gad_score)

        # 3. Alerts
        alerts, emergency = self.generate_alerts(data.phq9, phq_score, gad_score)

        return MentalHealthOutput(
            critical_message  = critical_message,
            phq9_score        = phq_score,
            phq9_severity     = phq_severity,
            gad7_score        = gad_score,
            gad7_severity     = gad_severity,
            alerts            = alerts,
            emergency         = emergency,
            depression_advice = self.depression_advice(phq_severity),
            anxiety_advice    = self.anxiety_advice(gad_severity),
        )