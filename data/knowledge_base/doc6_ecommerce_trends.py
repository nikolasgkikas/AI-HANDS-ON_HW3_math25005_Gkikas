"""Script to create a PDF document for the knowledge base."""
from fpdf import FPDF

def create_pdf():
    pdf = FPDF(format='A4')
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    
    # Title
    pdf.set_font("Helvetica", 'B', size=14)
    pdf.set_x(10)
    pdf.cell(190, 10, "E-commerce Trends and Future Outlook", align="C")
    pdf.ln(12)
    
    pdf.set_font("Helvetica", size=10)
    
    lines = [
        "E-COMMERCE GROWTH TRENDS",
        "",
        "The global e-commerce market has experienced explosive growth over the past decade.",
        "",
        "1. MOBILE COMMERCE",
        "Mobile shopping accounts for over 60% of all e-commerce traffic.",
        "Mobile payments like Apple Pay and Google Pay are becoming standard.",
        "",
        "2. SOCIAL COMMERCE", 
        "Social media platforms are major sales channels.",
        "Social commerce is projected to reach $1.2 trillion by 2025.",
        "",
        "3. ARTIFICIAL INTELLIGENCE",
        "AI recommendation engines drive 35% of Amazon revenue.",
        "Chatbots handle 80% of routine customer service inquiries.",
        "",
        "4. SUSTAINABILITY",
        "73% of consumers prefer sustainable brands.",
        "Carbon-neutral shipping options are becoming standard.",
        "",
        "5. SAME-DAY DELIVERY",
        "Amazon Prime Now offers 2-hour delivery in major cities.",
        "Micro-fulfillment centers are built closer to customers.",
        "",
        "6. AUGMENTED REALITY",
        "Virtual try-on reduces return rates by 25%.",
        "AR product demos increase conversion rates by 40%.",
        "",
        "7. SUBSCRIPTION COMMERCE",
        "Subscription box market grows at 18% annually.",
        "Predictive replenishment automatically reorders consumables.",
        "",
        "RETURN RATE REDUCTION",
        "ML models achieve ROC-AUC above 0.85 for return prediction.",
        "Key predictors: discount percentage, customer age, product category.",
        "",
        "FUTURE OUTLOOK",
        "Global e-commerce projected to reach $7.4 trillion by 2025.",
        "Cross-border e-commerce grows at 27% annually.",
    ]
    
    for line in lines:
        pdf.set_x(10)
        if line.isupper() and line != "":
            pdf.set_font("Helvetica", 'B', size=10)
            pdf.cell(190, 7, line)
            pdf.ln(7)
            pdf.set_font("Helvetica", size=10)
        elif line == "":
            pdf.ln(4)
        else:
            pdf.cell(190, 7, line)
            pdf.ln(7)
    
    pdf.output("data/knowledge_base/doc6_ecommerce_trends.pdf")
    print("PDF created successfully!")

if __name__ == "__main__":
    create_pdf()