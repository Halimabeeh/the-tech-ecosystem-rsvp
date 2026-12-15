from datetime import date

from django.core.management.base import BaseCommand

from applications.models import Challenge, HackathonCycle, PrizePackage


CHALLENGES = [
    {
        "slug": "climate-resilience",
        "title": "Climate-Ready Communities, Farming and Food Systems",
        "focus_area": "Climate, agriculture and sustainable livelihoods",
        "description": "Build practical technology for climate preparedness and early warning, climate-smart farming, food security, waste reduction and stronger agricultural markets.",
        "context": "Communities across Northeast Nigeria face climate risks such as flooding, drought and extreme weather, while farmers contend with changing seasons, limited agricultural information, post-harvest losses and barriers to markets. Environmental degradation and inefficient use of resources can add pressure to livelihoods and food systems.\n\nHow might technology help communities prepare for climate risks while enabling smallholder farmers and local food businesses to produce, preserve and sell food more sustainably? Teams may explore early warnings, farm and market information, water-efficient production, storage, recycling and circular approaches that fit local conditions.",
        "priority_areas": "Community-based flood and drought early-warning systems.\nClimate-risk information and SMS or voice alerts for rural communities.\nClimate-smart farming, agricultural advice and water-efficient production.\nFarm-to-market tools, price information and local market access.\nPost-harvest storage, food preservation and loss reduction.\nAgricultural enterprise tools and responsible access to finance.\nWaste reduction, recycling and circular use of agricultural resources.\nCommunity preparedness and coordination before and during climate-related emergencies.",
        "expected_outcomes": "Improved access to timely climate and agricultural information.\nBetter community preparedness for climate-related hazards.\nMore resilient and productive smallholder farming.\nReduced post-harvest food losses and stronger local market connections.\nMore sustainable use of resources and livelihood opportunities.",
        "potential_partners": "International Rescue Committee (IRC), Norwegian Refugee Council (NRC), Center for Advocacy, Transparency and Accountability Initiative (CATAI), Betso Charity Foundation, Goggoji Zumunchi Development Initiative (GZDI), Zenith Bank Plc, Union Bank of Nigeria Plc.",
    },
    {
        "slug": "climate-smart-agriculture",
        "title": "Climate-Smart Agriculture, Food Security and Sustainable Food Systems",
        "focus_area": "Agriculture and food systems",
        "description": "Technology that helps smallholder farmers improve productivity, adapt to changing climate, reduce post-harvest losses and access sustainable markets.",
        "context": "Agriculture remains an important source of livelihood across Northeast Nigeria. However, farmers face challenges associated with changing weather patterns, limited access to agricultural information, post-harvest losses, market inefficiencies and disruptions to agricultural value chains.\n\nHow might we use technology and innovation to help smallholder farmers improve productivity, adapt to changing climate conditions, reduce food losses and access sustainable agricultural markets?",
        "priority_areas": "Digital climate and agricultural advisory services.\nSmart irrigation and water-efficient farming solutions.\nAgricultural market access and price intelligence.\nPost-harvest preservation and storage technologies.\nDigital agricultural extension services.\nFarm-to-market supply-chain management.\nTechnology-enabled agricultural productivity monitoring.",
        "expected_outcomes": "Improved access to agricultural information.\nReduced post-harvest losses.\nBetter market opportunities for farmers.\nImproved climate adaptation in agricultural production.\nStronger and more efficient food systems.",
        "potential_partners": "",
    },
    {
        "slug": "humanitarian-recovery",
        "title": "Displacement, Humanitarian Coordination and Community Recovery",
        "focus_area": "Humanitarian response",
        "description": "Secure, accessible and responsible digital solutions that improve humanitarian coordination and help displaced and returning households access services and recovery opportunities.",
        "context": "Conflict, insecurity, displacement and economic disruption have affected households and communities across Northeast Nigeria. Displaced populations and returning households often face difficulties accessing essential services, livelihood opportunities, reliable information and recovery support.\n\nHow might we develop secure, accessible and responsible digital solutions that improve the coordination of humanitarian assistance, strengthen community recovery and help displaced and returning households access relevant services and opportunities?",
        "priority_areas": "Digital humanitarian service-referral platforms.\nCommunity needs-assessment and feedback systems.\nReturnee and host-community recovery information platforms.\nDigital livelihood and reintegration opportunity matching.\nMonitoring of community service gaps.\nTechnology-enabled coordination of recovery interventions.",
        "expected_outcomes": "Improved access to relevant humanitarian information.\nBetter coordination of community recovery initiatives.\nImproved visibility of service gaps.\nStronger inclusion of displaced and host communities.",
        "potential_partners": "International Rescue Committee (IRC), Norwegian Refugee Council (NRC), Betso Charity Foundation, Goggoji Zumunchi Development Initiative (GZDI).",
        "design_considerations": "Solutions must respect data protection, confidentiality, informed consent and the safety of vulnerable populations. They should not create unauthorised beneficiary databases or expose sensitive personal information.",
    },
    {
        "slug": "water-wash",
        "title": "Water Security, Sanitation and Climate-Resilient WASH",
        "focus_area": "Water, sanitation and hygiene",
        "description": "Affordable technologies for monitoring water availability and quality, improving water access and maintaining community water infrastructure.",
        "context": "Access to safe water, sanitation and hygiene remains an important development concern in underserved communities. Climate variability, population pressures, infrastructure challenges and inadequate monitoring can affect the availability and reliability of essential water services.\n\nHow might we develop affordable technologies that help communities monitor water availability, improve access to safe water, manage water infrastructure and respond to water-related challenges?",
        "priority_areas": "Digital borehole and water-point monitoring.\nWater-quality reporting and community alerts.\nSmart water distribution and usage monitoring.\nCommunity sanitation and hygiene reporting.\nMonitoring and reporting of damaged water facilities.\nTechnology-enabled community WASH management.",
        "expected_outcomes": "Improved monitoring of water infrastructure.\nBetter identification of water-service gaps.\nImproved community reporting and maintenance.\nStronger climate resilience in community water systems.",
        "potential_partners": "International Rescue Committee (IRC), Norwegian Refugee Council (NRC), Betso Charity Foundation, Goggoji Zumunchi Development Initiative (GZDI).",
    },
    {
        "slug": "youth-employability",
        "title": "Youth Employability, Digital Skills and Economic Reintegration",
        "focus_area": "Youth livelihoods",
        "description": "Technology that improves access to market-relevant skills, vocational training, employment, entrepreneurship and remote-work pathways.",
        "context": "Young people across Northeast Nigeria face barriers to accessing quality education, vocational training, employment and entrepreneurship opportunities. These challenges are particularly significant for young people affected by displacement, insecurity and economic hardship.\n\nHow might we use technology to improve access to market-relevant skills, vocational training, employment opportunities and enterprise development?",
        "priority_areas": "Digital skills assessment and credential platforms.\nAI-enabled career guidance and skills matching.\nDigital apprenticeship and job-placement systems.\nVocational training and employment opportunity platforms.\nEntrepreneurship and business incubation support.\nRemote-work and digital employment pathways.\nDigital talent identification and workforce management.",
        "expected_outcomes": "Improved access to employability opportunities.\nBetter alignment between skills and labour-market needs.\nStronger pathways into digital and traditional employment.\nIncreased economic participation among underserved young people.",
        "potential_partners": "International Rescue Committee (IRC), Norwegian Refugee Council (NRC), Betso Charity Foundation, Goggoji Zumunchi Development Initiative (GZDI), Northeast Women In Tech (NEWIT), Thinkers Leadership Mentoring Initiative (TLMI), Zenith Bank Plc, Union Bank of Nigeria Plc.",
    },
    {
        "slug": "community-health",
        "title": "Community Health, Nutrition and Disease Prevention",
        "focus_area": "Health and nutrition",
        "description": "Technology-enabled solutions that improve access to community health information, nutrition services, frontline-worker support and early risk reporting.",
        "context": "Communities across Northeast Nigeria experience challenges associated with access to healthcare, maternal and child health services, nutrition awareness, public-health information and disease prevention.\n\nHow might we develop technology-enabled solutions that improve community access to health information, strengthen nutrition awareness, support frontline health workers and facilitate early reporting of public-health risks?",
        "priority_areas": "Community health information and referral systems.\nMaternal and child health awareness platforms.\nDigital nutrition screening and referral support.\nCommunity disease surveillance and reporting.\nHealth education for underserved populations.\nHealth information access for displaced communities.",
        "expected_outcomes": "Improved access to relevant health information.\nStronger community health awareness.\nBetter referral and reporting systems.\nImproved support for frontline health workers.",
        "potential_partners": "International Rescue Committee (IRC), Norwegian Refugee Council (NRC), Betso Charity Foundation, Goggoji Zumunchi Development Initiative (GZDI).",
    },
    {
        "slug": "education-access",
        "title": "Learning, Digital Skills and Youth Employment",
        "focus_area": "Education, skills and youth livelihoods",
        "description": "Create accessible pathways from foundational learning and vocational skills to employment, entrepreneurship and economic opportunity for underserved young people.",
        "context": "Conflict, displacement, poverty and infrastructure challenges have disrupted education for many young people across Northeast Nigeria. At the same time, young people face barriers to market-relevant training, work experience, employment and entrepreneurship, especially in underserved communities.\n\nHow might technology connect young people to learning and practical skills, then help them use those skills to find work, start an enterprise or access new livelihood opportunities?",
        "priority_areas": "Offline and low-bandwidth learning and vocational training.\nDigital skills assessment, credentials and learner progress tools.\nApprenticeship, internship and job-matching platforms.\nCareer guidance linked to local labour-market needs.\nEntrepreneurship, mentorship and business-incubation support.\nRemote-work and digital employment pathways.\nLearning continuity and skills access for displaced and underserved youth.",
        "expected_outcomes": "Improved access to education and market-relevant skills.\nClearer pathways from training into employment and entrepreneurship.\nBetter connections between young people, employers and training providers.\nMore inclusive economic participation for underserved youth.",
        "potential_partners": "International Rescue Committee (IRC), Norwegian Refugee Council (NRC), Betso Charity Foundation, Goggoji Zumunchi Development Initiative (GZDI), Northeast Women In Tech (NEWIT), Thinkers Leadership Mentoring Initiative (TLMI), Zenith Bank Plc, Union Bank of Nigeria Plc.",
    },
    {
        "slug": "financial-inclusion",
        "title": "Financial Inclusion, MSME Recovery and Digital Enterprise Development",
        "focus_area": "Enterprise and finance",
        "description": "Digital tools that improve access to financial services, business management, markets and growth opportunities for small businesses and underserved entrepreneurs.",
        "context": "Micro, small and medium-sized enterprises play an important role in local economic development. However, many businesses across Northeast Nigeria face challenges involving access to finance, digital business tools, markets, business information and opportunities for growth.\n\nHow might we develop digital tools that improve access to financial services, business management, markets and enterprise opportunities for businesses affected by economic instability and displacement?",
        "priority_areas": "Digital bookkeeping and business management systems.\nFinancial literacy and responsible financial access.\nDigital market access for local producers.\nWomen-led enterprise support platforms.\nDigital payments and transaction management.\nBusiness recovery and enterprise opportunity matching.",
        "expected_outcomes": "Improved digital adoption among MSMEs.\nBetter business management and productivity.\nIncreased market access.\nImproved economic participation among women and underserved entrepreneurs.",
        "potential_partners": "Zenith Bank Plc, Union Bank of Nigeria Plc, Goggoji Zumunchi Development Initiative (GZDI).",
    },
    {
        "slug": "environment-waste",
        "title": "Environmental Sustainability, Waste Management and Green Innovation",
        "focus_area": "Environment and green economy",
        "description": "Practical innovations that reduce pollution, improve waste management, promote recycling and create opportunities through sustainable resource use.",
        "context": "Environmental degradation, poor waste management, pollution and inefficient resource utilisation affect community health, environmental quality and sustainable economic development.\n\nHow might we develop practical innovations that reduce environmental pollution, improve waste management, promote recycling and create economic opportunities through sustainable resource use?",
        "priority_areas": "Community waste collection and recycling platforms.\nDigital waste reporting and environmental monitoring.\nWaste-to-value and circular economy solutions.\nSustainable packaging and alternative materials.\nRenewable energy for community enterprises.\nGreen business and recycling entrepreneurship.",
        "expected_outcomes": "Improved community waste-management practices.\nReduced environmental pollution.\nIncreased recycling and resource recovery.\nNew opportunities for green entrepreneurship.",
        "potential_partners": "Center for Advocacy, Transparency and Accountability Initiative (CATAI), Betso Charity Foundation, International Rescue Committee (IRC), Norwegian Refugee Council (NRC).",
    },
    {
        "slug": "digital-governance",
        "title": "Digital Governance, Community Data and Public-Service Innovation",
        "focus_area": "Governance and public services",
        "description": "Digital technologies that help institutions identify community needs, coordinate interventions, monitor projects and improve essential public services.",
        "context": "Government institutions and development organisations require reliable information, effective coordination and efficient monitoring systems to plan interventions, allocate resources and respond to community needs.\n\nHow might we use digital technologies and data-driven systems to help government institutions and development organisations identify community needs, coordinate interventions, monitor projects and improve the delivery of essential public services?",
        "priority_areas": "Digital community needs-assessment systems.\nPublic infrastructure monitoring and reporting.\nDevelopment project monitoring and evaluation.\nCitizen feedback and engagement systems.\nDigital coordination between government agencies and development partners.\nEvidence-based planning and resource-allocation dashboards.",
        "expected_outcomes": "Improved access to community-level development information.\nStronger institutional coordination.\nImproved monitoring of development projects.\nMore efficient and evidence-based public-service delivery.",
        "potential_partners": "Center for Advocacy, Transparency and Accountability Initiative (CATAI), International Rescue Committee (IRC), Zenith Bank Plc, Union Bank of Nigeria Plc.",
    },
]


class Command(BaseCommand):
    help = "Load the five current challenge tracks and retain the other portfolio areas as archived."

    def handle(self, *args, **options):
        current_challenges = {
            "climate-resilience": 1,
            "water-wash": 4,
            "community-health": 6,
            "education-access": 7,
            "digital-governance": 10,
        }
        for position, challenge in enumerate(CHALLENGES, start=1):
            record, _ = Challenge.objects.get_or_create(
                slug=challenge["slug"],
                defaults={**challenge, "display_order": position},
            )
            active = challenge["slug"] in current_challenges
            display_order = current_challenges.get(challenge["slug"], position)
            updates = {}
            if record.is_active != active:
                updates["is_active"] = active
            if record.display_order != display_order:
                updates["display_order"] = display_order
            if updates:
                Challenge.objects.filter(pk=record.pk).update(**updates)

        # Keep the merged records for application history, while preventing
        # duplicate tracks from appearing in the application form.
        Challenge.objects.filter(slug="climate-smart-agriculture").update(is_active=False, display_order=2)
        Challenge.objects.filter(slug="youth-employability").update(is_active=False, display_order=5)
        Challenge.objects.filter(slug="humanitarian-recovery").update(is_active=False, display_order=3)
        Challenge.objects.filter(slug="financial-inclusion").update(is_active=False, display_order=8)
        Challenge.objects.filter(slug="environment-waste").update(is_active=False, display_order=9)

        HackathonCycle.objects.get_or_create(pk=1, defaults={
            "name": "The Hackathon · MIHub 5th Anniversary Series",
            "venue_name": "MIHub, Yola, Adamawa State, Nigeria",
            "programme_starts": date(2027, 2, 20),
            "programme_ends": date(2027, 3, 15),
            "applications_open_from": date(2026, 12, 16),
            "applications_close_on": date(2027, 1, 17),
            "deadline_note": "Submit by 11:59 p.m. WAT on the displayed deadline.",
            "applications_enabled": False,
        })
        cycle = HackathonCycle.objects.get(pk=1)
        changed_fields = []
        if cycle.applications_close_on is None or cycle.applications_close_on == date(2027, 1, 10):
            cycle.applications_close_on = date(2027, 1, 17)
            changed_fields.append("applications_close_on")
        if cycle.deadline_note == "Expected about one week before the hackathon; exact February date to be confirmed.":
            cycle.deadline_note = "Submit by 11:59 p.m. WAT on the displayed deadline."
            changed_fields.append("deadline_note")
        if changed_fields:
            cycle.save(update_fields=changed_fields + ["updated_at"])
        prize_defaults = [
            (PrizePackage.Category.FIRST, "First Main Award", 1),
            (PrizePackage.Category.SECOND, "Second Main Award", 2),
            (PrizePackage.Category.THIRD, "Third Main Award", 3),
            (PrizePackage.Category.FINALIST, "Finalist Recognition", 4),
        ]
        for category, title, display_order in prize_defaults:
            PrizePackage.objects.get_or_create(category=category, defaults={"title": title, "display_order": display_order})
        self.stdout.write(self.style.SUCCESS("Loaded five active challenge tracks, archived the remaining portfolio areas, and refreshed the application window and prize packages."))
