from datetime import date

from django.core.management.base import BaseCommand

from applications.models import Challenge, HackathonCycle, PrizePackage


CHALLENGES = [
    {
        "slug": "climate-resilience",
        "title": "Climate Resilience, Disaster Preparedness and Early Warning",
        "focus_area": "Climate and disaster resilience",
        "description": "Accessible, affordable, community-driven technologies that help vulnerable communities anticipate climate risks, receive timely warnings and coordinate preventive action.",
        "context": "Communities across Northeast Nigeria face increasing exposure to climate-related hazards, including flooding, drought, extreme weather conditions and environmental pressures that affect livelihoods, infrastructure and access to essential services.\n\nHow might we develop accessible, affordable and community-driven technologies that help vulnerable communities anticipate climate-related risks, receive timely warnings, assess potential threats and coordinate preventive action?",
        "priority_areas": "Community-based digital flood and drought early-warning systems.\nClimate-risk mapping and vulnerability monitoring.\nSMS, voice and mobile alerts for rural and underserved communities.\nDigital community disaster-preparedness and response platforms.\nAnticipatory action and climate-risk information systems.\nCommunity reporting and monitoring of climate-related hazards.",
        "expected_outcomes": "Improved access to timely climate-risk information.\nBetter community preparedness and awareness.\nImproved coordination between communities and response institutions.\nTechnology-enabled support for anticipatory humanitarian action.",
        "potential_partners": "IRC, GIZ, NRC, IOM, UNDP, NEMA, ADSEMA, NiMet, NIHSA, the European Union and climate-focused foundations.",
    },
    {
        "slug": "climate-smart-agriculture",
        "title": "Climate-Smart Agriculture, Food Security and Sustainable Food Systems",
        "focus_area": "Agriculture and food systems",
        "description": "Technology that helps smallholder farmers improve productivity, adapt to changing climate, reduce post-harvest losses and access sustainable markets.",
        "context": "Agriculture remains an important source of livelihood across Northeast Nigeria. However, farmers face challenges associated with changing weather patterns, limited access to agricultural information, post-harvest losses, market inefficiencies and disruptions to agricultural value chains.\n\nHow might we use technology and innovation to help smallholder farmers improve productivity, adapt to changing climate conditions, reduce food losses and access sustainable agricultural markets?",
        "priority_areas": "Digital climate and agricultural advisory services.\nSmart irrigation and water-efficient farming solutions.\nAgricultural market access and price intelligence.\nPost-harvest preservation and storage technologies.\nDigital agricultural extension services.\nFarm-to-market supply-chain management.\nTechnology-enabled agricultural productivity monitoring.",
        "expected_outcomes": "Improved access to agricultural information.\nReduced post-harvest losses.\nBetter market opportunities for farmers.\nImproved climate adaptation in agricultural production.\nStronger and more efficient food systems.",
        "potential_partners": "FAO, IFAD, GIZ, WFP, the World Bank, agricultural companies, state ministries of agriculture and agricultural research institutions.",
    },
    {
        "slug": "humanitarian-recovery",
        "title": "Displacement, Humanitarian Coordination and Community Recovery",
        "focus_area": "Humanitarian response",
        "description": "Secure, accessible and responsible digital solutions that improve humanitarian coordination and help displaced and returning households access services and recovery opportunities.",
        "context": "Conflict, insecurity, displacement and economic disruption have affected households and communities across Northeast Nigeria. Displaced populations and returning households often face difficulties accessing essential services, livelihood opportunities, reliable information and recovery support.\n\nHow might we develop secure, accessible and responsible digital solutions that improve the coordination of humanitarian assistance, strengthen community recovery and help displaced and returning households access relevant services and opportunities?",
        "priority_areas": "Digital humanitarian service-referral platforms.\nCommunity needs-assessment and feedback systems.\nReturnee and host-community recovery information platforms.\nDigital livelihood and reintegration opportunity matching.\nMonitoring of community service gaps.\nTechnology-enabled coordination of recovery interventions.",
        "expected_outcomes": "Improved access to relevant humanitarian information.\nBetter coordination of community recovery initiatives.\nImproved visibility of service gaps.\nStronger inclusion of displaced and host communities.",
        "potential_partners": "IOM, UNHCR, IRC, NRC, UNDP, NEMA, SEMA, the European Union and humanitarian foundations.",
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
        "potential_partners": "UNICEF, GIZ, IRC, NRC, WaterAid, WHO, the European Union, state water boards and local government authorities.",
    },
    {
        "slug": "youth-employability",
        "title": "Youth Employability, Digital Skills and Economic Reintegration",
        "focus_area": "Youth livelihoods",
        "description": "Technology that improves access to market-relevant skills, vocational training, employment, entrepreneurship and remote-work pathways.",
        "context": "Young people across Northeast Nigeria face barriers to accessing quality education, vocational training, employment and entrepreneurship opportunities. These challenges are particularly significant for young people affected by displacement, insecurity and economic hardship.\n\nHow might we use technology to improve access to market-relevant skills, vocational training, employment opportunities and enterprise development?",
        "priority_areas": "Digital skills assessment and credential platforms.\nAI-enabled career guidance and skills matching.\nDigital apprenticeship and job-placement systems.\nVocational training and employment opportunity platforms.\nEntrepreneurship and business incubation support.\nRemote-work and digital employment pathways.\nDigital talent identification and workforce management.",
        "expected_outcomes": "Improved access to employability opportunities.\nBetter alignment between skills and labour-market needs.\nStronger pathways into digital and traditional employment.\nIncreased economic participation among underserved young people.",
        "potential_partners": "IRC, GIZ, IOM, UNDP, UNICEF, Mastercard Foundation, Microsoft, Google, private employers and government skills-development agencies.",
    },
    {
        "slug": "community-health",
        "title": "Community Health, Nutrition and Disease Prevention",
        "focus_area": "Health and nutrition",
        "description": "Technology-enabled solutions that improve access to community health information, nutrition services, frontline-worker support and early risk reporting.",
        "context": "Communities across Northeast Nigeria experience challenges associated with access to healthcare, maternal and child health services, nutrition awareness, public-health information and disease prevention.\n\nHow might we develop technology-enabled solutions that improve community access to health information, strengthen nutrition awareness, support frontline health workers and facilitate early reporting of public-health risks?",
        "priority_areas": "Community health information and referral systems.\nMaternal and child health awareness platforms.\nDigital nutrition screening and referral support.\nCommunity disease surveillance and reporting.\nHealth education for underserved populations.\nHealth information access for displaced communities.",
        "expected_outcomes": "Improved access to relevant health information.\nStronger community health awareness.\nBetter referral and reporting systems.\nImproved support for frontline health workers.",
        "potential_partners": "WHO, UNICEF, IRC, UNFPA, WFP, Médecins Sans Frontières, government health institutions and healthcare companies.",
    },
    {
        "slug": "education-access",
        "title": "Education Access, Learning Recovery and Child Protection",
        "focus_area": "Education",
        "description": "Affordable and accessible solutions that help underserved and displaced learners access education, recover learning and stay connected to safe opportunities.",
        "context": "Conflict, displacement, poverty and infrastructure challenges have disrupted educational opportunities for many children and young people across Northeast Nigeria.\n\nHow might we develop affordable and accessible solutions that help out-of-school children, displaced learners and underserved communities access education, recover learning losses and remain connected to educational opportunities?",
        "priority_areas": "Offline and low-bandwidth digital learning platforms.\nAI-assisted foundational learning support.\nLearning assessment and progress-monitoring systems.\nDigital education continuity for displaced learners.\nSchool attendance and learning-recovery systems.\nSafe child-protection information and referral pathways.",
        "expected_outcomes": "Improved access to learning opportunities.\nIncreased inclusion of underserved learners.\nBetter learning monitoring and assessment.\nImproved continuity of education during emergencies.",
        "potential_partners": "UNICEF, UNESCO, Education Cannot Wait, Save the Children, IRC, NRC, education foundations and state education ministries.",
    },
    {
        "slug": "financial-inclusion",
        "title": "Financial Inclusion, MSME Recovery and Digital Enterprise Development",
        "focus_area": "Enterprise and finance",
        "description": "Digital tools that improve access to financial services, business management, markets and growth opportunities for small businesses and underserved entrepreneurs.",
        "context": "Micro, small and medium-sized enterprises play an important role in local economic development. However, many businesses across Northeast Nigeria face challenges involving access to finance, digital business tools, markets, business information and opportunities for growth.\n\nHow might we develop digital tools that improve access to financial services, business management, markets and enterprise opportunities for businesses affected by economic instability and displacement?",
        "priority_areas": "Digital bookkeeping and business management systems.\nFinancial literacy and responsible financial access.\nDigital market access for local producers.\nWomen-led enterprise support platforms.\nDigital payments and transaction management.\nBusiness recovery and enterprise opportunity matching.",
        "expected_outcomes": "Improved digital adoption among MSMEs.\nBetter business management and productivity.\nIncreased market access.\nImproved economic participation among women and underserved entrepreneurs.",
        "potential_partners": "GIZ, IFC, the World Bank, Bank of Industry, SMEDAN, development finance institutions, commercial banks, fintech companies and Mastercard Foundation.",
    },
    {
        "slug": "environment-waste",
        "title": "Environmental Sustainability, Waste Management and Green Innovation",
        "focus_area": "Environment and green economy",
        "description": "Practical innovations that reduce pollution, improve waste management, promote recycling and create opportunities through sustainable resource use.",
        "context": "Environmental degradation, poor waste management, pollution and inefficient resource utilisation affect community health, environmental quality and sustainable economic development.\n\nHow might we develop practical innovations that reduce environmental pollution, improve waste management, promote recycling and create economic opportunities through sustainable resource use?",
        "priority_areas": "Community waste collection and recycling platforms.\nDigital waste reporting and environmental monitoring.\nWaste-to-value and circular economy solutions.\nSustainable packaging and alternative materials.\nRenewable energy for community enterprises.\nGreen business and recycling entrepreneurship.",
        "expected_outcomes": "Improved community waste-management practices.\nReduced environmental pollution.\nIncreased recycling and resource recovery.\nNew opportunities for green entrepreneurship.",
        "potential_partners": "GIZ, UNDP, UNEP, NESREA, state environmental ministries, local governments, recycling companies and renewable energy businesses.",
    },
    {
        "slug": "digital-governance",
        "title": "Digital Governance, Community Data and Public-Service Innovation",
        "focus_area": "Governance and public services",
        "description": "Digital technologies that help institutions identify community needs, coordinate interventions, monitor projects and improve essential public services.",
        "context": "Government institutions and development organisations require reliable information, effective coordination and efficient monitoring systems to plan interventions, allocate resources and respond to community needs.\n\nHow might we use digital technologies and data-driven systems to help government institutions and development organisations identify community needs, coordinate interventions, monitor projects and improve the delivery of essential public services?",
        "priority_areas": "Digital community needs-assessment systems.\nPublic infrastructure monitoring and reporting.\nDevelopment project monitoring and evaluation.\nCitizen feedback and engagement systems.\nDigital coordination between government agencies and development partners.\nEvidence-based planning and resource-allocation dashboards.",
        "expected_outcomes": "Improved access to community-level development information.\nStronger institutional coordination.\nImproved monitoring of development projects.\nMore efficient and evidence-based public-service delivery.",
        "potential_partners": "UNDP, the World Bank, IOM, GIZ, FCDO, state governments, local government authorities, the National Bureau of Statistics and technology companies.",
    },
]


class Command(BaseCommand):
    help = "Load or update the ten challenge areas from MIHub's Innovation Challenge Portfolio."

    def handle(self, *args, **options):
        for position, challenge in enumerate(CHALLENGES, start=1):
            Challenge.objects.get_or_create(
                slug=challenge["slug"],
                defaults={**challenge, "display_order": position},
            )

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
        self.stdout.write(self.style.SUCCESS("Loaded or refreshed 10 detailed challenge areas, the application window and four editable prize packages."))
