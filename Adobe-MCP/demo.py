from analytics_api import AnalyticsAPI
from sdr_generator import SDRGenerator
from config import RSID


def main():

    analytics = AnalyticsAPI()

    print(f"\nGenerating SDR for Report Suite: {RSID}\n")

    # Fetch Analytics Metadata
    evars = analytics.get_custom_evars()
    props = analytics.get_custom_props()
    events = analytics.get_custom_events()

    print(f"eVars  : {len(evars)}")
    print(f"Props  : {len(props)}")
    print(f"Events : {len(events)}")

    # Generate Excel SDR
    generator = SDRGenerator()

    filename = generator.generate(
        RSID,
        evars,
        props,
        events
    )

    print(f"\n✅ SDR generated successfully.")
    print(f"📄 File: {filename}")


if __name__ == "__main__":
    main()