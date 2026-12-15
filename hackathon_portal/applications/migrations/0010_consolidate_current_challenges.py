from django.db import migrations


MERGED_CHALLENGES = {
    "climate-resilience": {
        "title": "Climate-Ready Communities, Farming and Food Systems",
        "focus_area": "Climate, agriculture and sustainable livelihoods",
        "description": "Build practical technology for climate preparedness and early warning, climate-smart farming, food security, waste reduction and stronger agricultural markets.",
        "context": "Communities across Northeast Nigeria face climate risks such as flooding, drought and extreme weather, while farmers contend with changing seasons, limited agricultural information, post-harvest losses and barriers to markets. Environmental degradation and inefficient use of resources can add pressure to livelihoods and food systems.\n\nHow might technology help communities prepare for climate risks while enabling smallholder farmers and local food businesses to produce, preserve and sell food more sustainably? Teams may explore early warnings, farm and market information, water-efficient production, storage, recycling and circular approaches that fit local conditions.",
        "priority_areas": "Community-based flood and drought early-warning systems.\nClimate-risk information and SMS or voice alerts for rural communities.\nClimate-smart farming, agricultural advice and water-efficient production.\nFarm-to-market tools, price information and local market access.\nPost-harvest storage, food preservation and loss reduction.\nAgricultural enterprise tools and responsible access to finance.\nWaste reduction, recycling and circular use of agricultural resources.\nCommunity preparedness and coordination before and during climate-related emergencies.",
        "expected_outcomes": "Improved access to timely climate and agricultural information.\nBetter community preparedness for climate-related hazards.\nMore resilient and productive smallholder farming.\nReduced post-harvest food losses and stronger local market connections.\nMore sustainable use of resources and livelihood opportunities.",
        "potential_partners": "International Rescue Committee (IRC), Norwegian Refugee Council (NRC), Center for Advocacy, Transparency and Accountability Initiative (CATAI), Betso Charity Foundation, Goggoji Zumunchi Development Initiative (GZDI), Zenith Bank Plc, Union Bank of Nigeria Plc.",
    },
    "education-access": {
        "title": "Learning, Digital Skills and Youth Employment",
        "focus_area": "Education, skills and youth livelihoods",
        "description": "Create accessible pathways from foundational learning and vocational skills to employment, entrepreneurship and economic opportunity for underserved young people.",
        "context": "Conflict, displacement, poverty and infrastructure challenges have disrupted education for many young people across Northeast Nigeria. At the same time, young people face barriers to market-relevant training, work experience, employment and entrepreneurship, especially in underserved communities.\n\nHow might technology connect young people to learning and practical skills, then help them use those skills to find work, start an enterprise or access new livelihood opportunities?",
        "priority_areas": "Offline and low-bandwidth learning and vocational training.\nDigital skills assessment, credentials and learner progress tools.\nApprenticeship, internship and job-matching platforms.\nCareer guidance linked to local labour-market needs.\nEntrepreneurship, mentorship and business-incubation support.\nRemote-work and digital employment pathways.\nLearning continuity and skills access for displaced and underserved youth.",
        "expected_outcomes": "Improved access to education and market-relevant skills.\nClearer pathways from training into employment and entrepreneurship.\nBetter connections between young people, employers and training providers.\nMore inclusive economic participation for underserved youth.",
        "potential_partners": "International Rescue Committee (IRC), Norwegian Refugee Council (NRC), Betso Charity Foundation, Goggoji Zumunchi Development Initiative (GZDI), Northeast Women In Tech (NEWIT), Thinkers Leadership Mentoring Initiative (TLMI), Zenith Bank Plc, Union Bank of Nigeria Plc.",
    },
    "water-wash": {
        "potential_partners": "International Rescue Committee (IRC), Norwegian Refugee Council (NRC), Betso Charity Foundation, Goggoji Zumunchi Development Initiative (GZDI).",
    },
    "community-health": {
        "potential_partners": "International Rescue Committee (IRC), Norwegian Refugee Council (NRC), Betso Charity Foundation, Goggoji Zumunchi Development Initiative (GZDI).",
    },
    "digital-governance": {
        "potential_partners": "Center for Advocacy, Transparency and Accountability Initiative (CATAI), International Rescue Committee (IRC), Zenith Bank Plc, Union Bank of Nigeria Plc.",
    },
    "climate-smart-agriculture": {
        "potential_partners": "",
    },
    "humanitarian-recovery": {
        "potential_partners": "International Rescue Committee (IRC), Norwegian Refugee Council (NRC), Betso Charity Foundation, Goggoji Zumunchi Development Initiative (GZDI).",
    },
    "youth-employability": {
        "potential_partners": "International Rescue Committee (IRC), Norwegian Refugee Council (NRC), Betso Charity Foundation, Goggoji Zumunchi Development Initiative (GZDI), Northeast Women In Tech (NEWIT), Thinkers Leadership Mentoring Initiative (TLMI), Zenith Bank Plc, Union Bank of Nigeria Plc.",
    },
    "financial-inclusion": {
        "potential_partners": "Zenith Bank Plc, Union Bank of Nigeria Plc, Goggoji Zumunchi Development Initiative (GZDI).",
    },
    "environment-waste": {
        "potential_partners": "Center for Advocacy, Transparency and Accountability Initiative (CATAI), Betso Charity Foundation, International Rescue Committee (IRC), Norwegian Refugee Council (NRC).",
    },
}


def consolidate_challenges(apps, schema_editor):
    Challenge = apps.get_model("applications", "Challenge")
    for slug, fields in MERGED_CHALLENGES.items():
        Challenge.objects.filter(slug=slug).update(**fields)

    # Keep the original rows so past applications and reviewer records retain
    # their original challenge reference. They are archived from new sign-ups.
    positions = {
        "climate-resilience": (True, 1),
        "climate-smart-agriculture": (False, 2),
        "humanitarian-recovery": (False, 3),
        "water-wash": (True, 4),
        "youth-employability": (False, 5),
        "community-health": (True, 6),
        "education-access": (True, 7),
        "financial-inclusion": (False, 8),
        "environment-waste": (False, 9),
        "digital-governance": (True, 10),
    }
    for slug, (is_active, display_order) in positions.items():
        Challenge.objects.filter(slug=slug).update(
            is_active=is_active,
            display_order=display_order,
        )


class Migration(migrations.Migration):
    dependencies = [("applications", "0009_populate_challenge_portfolio_details")]

    operations = [
        migrations.RunPython(consolidate_challenges, migrations.RunPython.noop),
    ]
