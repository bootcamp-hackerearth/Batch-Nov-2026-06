from uuid import UUID
# ==========================================
# PATTERN ALERTS MENU
# ==========================================

def view_pattern_alerts_menu(services):
    while True:
        print("\n" + "=" * 50)
        print("       Pattern Alerts")
        print("=" * 50)
        print("1. View All Pattern Alerts")
        print("2. View Linked Pattern Alerts")
        print("3. Review Pattern Alerts")
        print("4. Exit")
        print("=" * 50)

        choice = input("Enter your choice (1-4): ").strip()
        pattern_detection_service = services["pattern_detection_service"]
        if choice == "1":
            print("View All Pattern Alerts")
            pattern_detection_service.display_all_alerts()
            
        elif choice == "2":
            print("Link Pattern Alerts")
            alert_id = UUID(input("Enter alert_id: "))
            pattern_detection_service.link_alert(alert_id)
            print(f"Pattern linked {alert_id}")
            
        elif choice == "3":
            print("Review Pattern Alerts")
            alert_id = UUID(input("Enter alert_id: "))
            pattern_detection_service.review_alert(alert_id)
            print(f"Pattern Reviwed {alert_id}")
        
        elif choice == "4":
            print("Exiting View Pattern Alerts...")
            break
        else:
            print("Invalid choice. Please select between 1 and 4.")