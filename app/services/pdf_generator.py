"""
PDF report generation module
"""
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from datetime import datetime
import io


class PDFGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()

    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        ))

        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=12,
            textColor=colors.darkgreen
        ))

        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=6,
            alignment=TA_LEFT
        ))

        self.styles.add(ParagraphStyle(
            name='RiskStyle',
            parent=self.styles['Normal'],
            fontSize=12,
            spaceAfter=6,
            textColor=colors.red,
            alignment=TA_LEFT
        ))

    def generate_investment_report(self, user_data, analysis_result, allocation_data, advice_data, market_data=None):
        """Generate comprehensive investment report PDF"""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)

        story = []

        # Title
        story.append(Paragraph("AI-Driven Investment Advisor Report", self.styles['CustomTitle']))
        story.append(Spacer(1, 12))

        # Date
        story.append(Paragraph(
            f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}",
            self.styles['CustomBody']
        ))
        story.append(Spacer(1, 20))

        # Profile Section
        story.append(Paragraph("Personal Financial Profile", self.styles['CustomSubtitle']))
        story.append(Spacer(1, 12))

        profile_data = [
            ['Age', str(user_data.get('age', 'N/A'))],
            ['Annual Income', f"${user_data.get('income', 0):,.2f}"],
            ['Annual Expenses', f"${user_data.get('expenses', 0):,.2f}"],
            ['Current Savings', f"${user_data.get('savings', 0):,.2f}"],
            ['Risk Tolerance', analysis_result.get('risk_category', 'N/A').title()],
            ['Risk Score', f"{analysis_result.get('risk_score', 0):.2f}"],
            ['Expected Return', f"{analysis_result.get('expected_return', 0):.1%}"]
        ]

        story.append(Table(profile_data))
        story.append(Spacer(1, 20))

        # Allocation Section
        story.append(Paragraph("Recommended Investment Allocation", self.styles['CustomSubtitle']))
        story.append(Spacer(1, 12))

        allocation_data_table = [['Category', 'Percentage', 'Amount', 'Description']]

        for category, data in allocation_data.items():

            # ✅ HANDLE BOTH dict AND float
            if isinstance(data, dict):
                percentage = data.get('percentage', 0)
                amount = data.get('amount', 0)
                description = data.get('description', 'N/A')
            else:
                percentage = data * 100
                amount = 0
                description = "N/A"

            allocation_data_table.append([
                category.replace('_', ' ').title(),
                f"{percentage:.1f}%",
                f"${amount:,.2f}",
                description
            ])

        story.append(Table(allocation_data_table))
        story.append(Spacer(1, 20))

        # Recommendations
        story.append(Paragraph("Recommendations", self.styles['CustomSubtitle']))
        story.append(Spacer(1, 12))

        story.append(Paragraph(
            f"<b>Summary:</b> {advice_data.get('summary', 'No summary available.')}",
            self.styles['CustomBody']
        ))

        for i, rec in enumerate(advice_data.get('recommendations', []), 1):
            story.append(Paragraph(f"{i}. {rec}", self.styles['CustomBody']))

        story.append(Spacer(1, 20))

        # Market Data
        if market_data:
            story.append(Paragraph("Market Overview", self.styles['CustomSubtitle']))
            story.append(Spacer(1, 12))

            market_table = [['Symbol', 'Price', 'Change', 'Volume']]

            for symbol, data in market_data.items():
                market_table.append([
                    symbol,
                    f"${data.get('current_price', 0):.2f}",
                    f"{data.get('change_percent', 0):.2f}%",
                    f"{data.get('volume', 0):,}"
                ])

            story.append(Table(market_table))

        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()

    def generate_simple_report(self, user_data, analysis_result, allocation_data):
        """Generate quick summary PDF"""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)

        story = []

        story.append(Paragraph("Quick Investment Summary", self.styles['CustomTitle']))
        story.append(Spacer(1, 20))

        story.append(Paragraph(
            f"Risk: {analysis_result.get('risk_category', 'N/A').title()}",
            self.styles['RiskStyle']
        ))

        story.append(Paragraph(
            f"Return: {analysis_result.get('expected_return', 0):.1%}",
            self.styles['CustomBody']
        ))

        story.append(Spacer(1, 12))

        # ✅ SAFE SORTING FIX
        sorted_allocations = sorted(
            allocation_data.items(),
            key=lambda x: x[1]['percentage'] if isinstance(x[1], dict) else x[1],
            reverse=True
        )

        for i, (category, data) in enumerate(sorted_allocations[:3], 1):

            if isinstance(data, dict):
                percentage = data.get('percentage', 0)
                amount = data.get('amount', 0)
            else:
                percentage = data * 100
                amount = 0

            story.append(Paragraph(
                f"{i}. {category}: {percentage:.1f}% (${amount:,.2f})",
                self.styles['CustomBody']
            ))

        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()