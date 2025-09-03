# Import tools for easy access
try:
    from owl.utils.tools.email_tool import send_email_tool, EmailToolkit
except ImportError:
    print("Email tools not available")

try:
    from owl.utils.tools.browser_use_tool import web_search_tool, web_task_tool, BrowserUseToolkit
except ImportError:
    print("Browser tools not available")

try:
    from owl.utils.tools.travel_tool import book_flight_tool, book_hotel_tool, TravelToolkit
except ImportError:
    print("Travel tools not available")

try:
    from owl.utils.tools.kitchen_tool import order_food_tool, KitchenToolkit
except ImportError:
    print("Kitchen tools not available")

try:
    from owl.utils.tools.teacher_tool import TeacherToolkit
except ImportError:
    print("Teacher tools not available")

try:
    from owl.utils.tools.rsvp_tool import RSVPToolkit
    # Individual RSVP tools
    rsvp_toolkit = RSVPToolkit()

except ImportError:
    print("RSVP tools not available")

try:
    from owl.utils.tools.fin_sight import (
        FinSightTool,
        # Individual FinSight tools
        process_document_ocr_tool,
        categorize_expense_tool,
        forecast_burn_tool,
        detect_anomalies_tool
    )
except ImportError:
    print("FinSight tools not available")

try:
    from owl.utils.tools.language_tool import (
        LanguageToolkit,
        # Individual language tools
        get_supported_languages_tool,
        translate_text_tool,
        generate_lesson_tool,
        track_progress_tool,
        get_vocabulary_list_tool
    )
except ImportError:
    print("Language tools not available")

