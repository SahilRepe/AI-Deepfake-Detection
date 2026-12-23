from fpdf import FPDF
from datetime import datetime
import os


class ReportGenerator:
    def __init__(self):
        self.report_dir = "reports"
        os.makedirs(self.report_dir, exist_ok=True)

    def generate(self, task_id, result, blockchain_hash, heatmap_path=None):
        pdf = FPDF()
        pdf.add_page()

        pdf.set_font("Arial", "B", 16)
        pdf.cell(200, 10, "AI Deepfake Detection Report", ln=1, align="C")
        pdf.ln(10)

        pdf.set_font("Arial", "B", 12)
        pdf.cell(200, 10, f"Report ID: {task_id}", ln=1)
        pdf.cell(200, 10, f'Date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', ln=1)
        pdf.ln(5)

        pdf.set_font("Arial", "B", 14)
        pdf.cell(200, 10, "Detection Results:", ln=1)
        pdf.set_font("Arial", "", 12)
        pdf.cell(200, 10, f'Prediction: {result["prediction"]}', ln=1)
        pdf.cell(200, 10, f'Confidence: {result["confidence"]}%', ln=1)
        pdf.ln(5)

        pdf.set_font("Arial", "B", 14)
        pdf.cell(200, 10, "Blockchain Verification:", ln=1)
        pdf.set_font("Arial", "", 10)
        pdf.multi_cell(0, 5, f"SHA-256 Hash: {blockchain_hash}")
        pdf.ln(5)

        pdf.set_font("Arial", "B", 14)
        pdf.cell(200, 10, "Model Analysis:", ln=1)
        pdf.set_font("Arial", "", 12)
        for model, output in result.get("model_outputs", {}).items():
            pdf.cell(200, 10, f"{model}: {output}", ln=1)

        if heatmap_path and os.path.exists(heatmap_path):
            pdf.add_page()
            pdf.set_font("Arial", "B", 14)
            pdf.cell(200, 10, "Heatmap Analysis:", ln=1)
            pdf.image(heatmap_path, x=50, y=30, w=100)

        report_path = f"{self.report_dir}/{task_id}_report.pdf"
        pdf.output(report_path)

        return report_path
