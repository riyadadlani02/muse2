from camel.toolkits import FunctionTool
from typing import List
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class TeacherToolkit:
    """A toolkit for suggesting courses and roadmaps for different learning tracks."""

    def __init__(self):
        """Initialize the TeacherToolkit."""
        # No external API dependencies required for this tool
        print("TeacherToolkit initialized successfully")

        # Define the available tracks
        self.available_tracks = ["python-training", "softskills", "cybersecurity"]

        # Initialize course data for each track
        self._initialize_course_data()

    def _initialize_course_data(self):
        """Initialize the course and roadmap data for all tracks."""
        # Python Training track
        self.python_courses = [
            {
                "id": "py-001",
                "title": "Python Fundamentals",
                "description": "Learn the basics of Python programming, including syntax, data types, and control structures.",
                "duration": "8 hours",
                "level": "Beginner",
                "instructor": "John Smith",
                "topics": ["Python Syntax", "Variables", "Data Types", "Control Flow", "Functions"],
                "prerequisites": None,
                "resources": ["Python.org", "Codecademy", "W3Schools"]
            },
            {
                "id": "py-002",
                "title": "Intermediate Python",
                "description": "Expand your Python skills with object-oriented programming, file handling, and error handling.",
                "duration": "10 hours",
                "level": "Intermediate",
                "instructor": "Jane Doe",
                "topics": ["OOP", "File I/O", "Error Handling", "Modules", "Packages"],
                "prerequisites": ["py-001"],
                "resources": ["Real Python", "Python Documentation", "GitHub Examples"]
            },
            {
                "id": "py-003",
                "title": "Data Structures and Algorithms in Python",
                "description": "Learn essential data structures and algorithms using Python.",
                "duration": "15 hours",
                "level": "Intermediate",
                "instructor": "Michael Johnson",
                "topics": ["Lists", "Dictionaries", "Sets", "Sorting Algorithms", "Search Algorithms"],
                "prerequisites": ["py-001", "py-002"],
                "resources": ["LeetCode", "HackerRank", "AlgoExpert"]
            },
            {
                "id": "py-004",
                "title": "Web Development with Flask",
                "description": "Build web applications using the Flask microframework.",
                "duration": "12 hours",
                "level": "Intermediate",
                "instructor": "Sarah Wilson",
                "topics": ["HTTP Basics", "Routing", "Templates", "Forms", "Database Integration"],
                "prerequisites": ["py-001", "py-002"],
                "resources": ["Flask Documentation", "Real Python", "GitHub Examples"]
            },
            {
                "id": "py-005",
                "title": "Data Analysis with Pandas",
                "description": "Learn data manipulation and analysis with the Pandas library.",
                "duration": "10 hours",
                "level": "Intermediate",
                "instructor": "David Brown",
                "topics": ["DataFrames", "Data Cleaning", "Data Visualization", "Statistical Analysis"],
                "prerequisites": ["py-001", "py-002"],
                "resources": ["Pandas Documentation", "Kaggle", "DataCamp"]
            },
            {
                "id": "py-006",
                "title": "Machine Learning with Python",
                "description": "Introduction to machine learning concepts and implementation with scikit-learn.",
                "duration": "20 hours",
                "level": "Advanced",
                "instructor": "Emily Chen",
                "topics": ["Supervised Learning", "Unsupervised Learning", "Model Evaluation", "Feature Engineering"],
                "prerequisites": ["py-001", "py-002", "py-005"],
                "resources": ["scikit-learn Documentation", "Kaggle", "Coursera"]
            },
            {
                "id": "py-007",
                "title": "Advanced Python Concepts",
                "description": "Master advanced Python features like decorators, generators, and context managers.",
                "duration": "8 hours",
                "level": "Advanced",
                "instructor": "Robert Miller",
                "topics": ["Decorators", "Generators", "Context Managers", "Metaclasses", "Concurrency"],
                "prerequisites": ["py-001", "py-002"],
                "resources": ["Python Documentation", "Real Python", "GitHub Examples"]
            },
            {
                "id": "py-008",
                "title": "Testing and Debugging in Python",
                "description": "Learn best practices for testing and debugging Python applications.",
                "duration": "6 hours",
                "level": "Intermediate",
                "instructor": "Jennifer Lee",
                "topics": ["Unit Testing", "Integration Testing", "Debugging Tools", "Test-Driven Development"],
                "prerequisites": ["py-001", "py-002"],
                "resources": ["pytest Documentation", "Python Documentation"]
            }
        ]

        # Python Training roadmaps
        self.python_roadmaps = [
            {
                "id": "py-roadmap-beginner",
                "title": "Python Developer Foundations",
                "description": "Build a solid foundation in Python programming for general software development.",
                "courses": ["py-001", "py-002", "py-003", "py-007", "py-008"],
                "total_duration": "47 hours",
                "level": "Beginner to Advanced"
            },
            {
                "id": "py-roadmap-data",
                "title": "Python for Data Science",
                "description": "Master Python for data analysis, visualization, and machine learning.",
                "courses": ["py-001", "py-002", "py-005", "py-006"],
                "total_duration": "48 hours",
                "level": "Beginner to Advanced"
            },
            {
                "id": "py-roadmap-web",
                "title": "Python Web Development",
                "description": "Learn how to build web applications with Python.",
                "courses": ["py-001", "py-002", "py-004", "py-008"],
                "total_duration": "36 hours",
                "level": "Beginner to Intermediate"
            }
        ]

        # Soft Skills track
        self.softskills_courses = [
            {
                "id": "ss-001",
                "title": "Effective Communication",
                "description": "Learn how to communicate clearly and effectively in professional settings.",
                "duration": "6 hours",
                "level": "All Levels",
                "instructor": "Emma Johnson",
                "topics": ["Active Listening", "Clear Expression", "Nonverbal Communication", "Giving Feedback"],
                "prerequisites": None,
                "resources": ["Communication Exercises", "Role-playing Scenarios"]
            },
            {
                "id": "ss-002",
                "title": "Time Management and Productivity",
                "description": "Master techniques to manage your time efficiently and boost productivity.",
                "duration": "5 hours",
                "level": "All Levels",
                "instructor": "Carlos Rivera",
                "topics": ["Prioritization", "Goal Setting", "Procrastination", "Tools and Techniques"],
                "prerequisites": None,
                "resources": ["Productivity Apps", "Time Tracking Tools"]
            },
            {
                "id": "ss-003",
                "title": "Leadership Skills",
                "description": "Develop leadership skills to inspire and guide teams to achieve their goals.",
                "duration": "8 hours",
                "level": "Intermediate",
                "instructor": "Grace Lee",
                "topics": ["Emotional Intelligence", "Delegation", "Motivation", "Conflict Resolution"],
                "prerequisites": ["ss-001"],
                "resources": ["Leadership Case Studies", "Team Exercises"]
            },
            {
                "id": "ss-004",
                "title": "Critical Thinking and Problem Solving",
                "description": "Learn frameworks for logical thinking, analysis, and effective problem solving.",
                "duration": "7 hours",
                "level": "Intermediate",
                "instructor": "David Thompson",
                "topics": ["Analytical Thinking", "Decision Making", "Problem-Solving Frameworks", "Logical Fallacies"],
                "prerequisites": None,
                "resources": ["Problem-Solving Exercises", "Case Studies"]
            },
            {
                "id": "ss-005",
                "title": "Effective Presentation Skills",
                "description": "Master the art of creating and delivering impactful presentations.",
                "duration": "6 hours",
                "level": "All Levels",
                "instructor": "Sophia Martinez",
                "topics": ["Content Structure", "Visual Aids", "Delivery Techniques", "Handling Q&A"],
                "prerequisites": ["ss-001"],
                "resources": ["Presentation Templates", "Practice Videos"]
            },
            {
                "id": "ss-006",
                "title": "Negotiation and Influence",
                "description": "Learn strategies to negotiate effectively and ethically influence others.",
                "duration": "7 hours",
                "level": "Intermediate",
                "instructor": "James Wilson",
                "topics": ["Preparation", "Value Creation", "Persuasion Techniques", "Win-Win Strategies"],
                "prerequisites": ["ss-001"],
                "resources": ["Negotiation Exercises", "Role Playing Scenarios"]
            },
            {
                "id": "ss-007",
                "title": "Teamwork and Collaboration",
                "description": "Enhance your ability to work effectively in teams and collaborate across boundaries.",
                "duration": "5 hours",
                "level": "All Levels",
                "instructor": "Lisa Brown",
                "topics": ["Team Dynamics", "Collaboration Tools", "Cross-functional Collaboration", "Giving and Receiving Feedback"],
                "prerequisites": None,
                "resources": ["Team Building Exercises", "Collaboration Tools"]
            },
            {
                "id": "ss-008",
                "title": "Emotional Intelligence in the Workplace",
                "description": "Develop emotional intelligence to navigate workplace relationships effectively.",
                "duration": "6 hours",
                "level": "All Levels",
                "instructor": "Mark Anderson",
                "topics": ["Self-awareness", "Self-regulation", "Empathy", "Social Skills"],
                "prerequisites": None,
                "resources": ["EQ Assessment Tools", "Practice Exercises"]
            }
        ]

        # Soft Skills roadmaps
        self.softskills_roadmaps = [
            {
                "id": "ss-roadmap-essential",
                "title": "Essential Professional Skills",
                "description": "Build foundational skills for professional success in any career.",
                "courses": ["ss-001", "ss-002", "ss-004", "ss-007"],
                "total_duration": "23 hours",
                "level": "All Levels"
            },
            {
                "id": "ss-roadmap-leadership",
                "title": "Leadership Development",
                "description": "Develop comprehensive skills for effective leadership.",
                "courses": ["ss-001", "ss-003", "ss-006", "ss-008"],
                "total_duration": "27 hours",
                "level": "Intermediate"
            },
            {
                "id": "ss-roadmap-communication",
                "title": "Communication and Influence",
                "description": "Master the art of effective communication and persuasion.",
                "courses": ["ss-001", "ss-005", "ss-006", "ss-008"],
                "total_duration": "25 hours",
                "level": "All Levels to Intermediate"
            }
        ]

        # Cybersecurity track
        self.cybersecurity_courses = [
            {
                "id": "cs-001",
                "title": "Cybersecurity Fundamentals",
                "description": "Introduction to core cybersecurity concepts, terminology, and principles.",
                "duration": "10 hours",
                "level": "Beginner",
                "instructor": "Alex Rodriguez",
                "topics": ["Security Principles", "Threat Landscape", "Basic Cryptography", "Access Control"],
                "prerequisites": None,
                "resources": ["NIST Guidelines", "OWASP Resources", "CIS Controls"]
            },
            {
                "id": "cs-002",
                "title": "Network Security",
                "description": "Learn to secure networks from various types of attacks and threats.",
                "duration": "12 hours",
                "level": "Intermediate",
                "instructor": "Michelle Park",
                "topics": ["Network Protocols", "Firewalls", "IDS/IPS", "VPNs", "Network Monitoring"],
                "prerequisites": ["cs-001"],
                "resources": ["Wireshark", "NIST SP 800-41", "Network Security Tools"]
            },
            {
                "id": "cs-003",
                "title": "Web Application Security",
                "description": "Understand common web vulnerabilities and how to protect against them.",
                "duration": "14 hours",
                "level": "Intermediate",
                "instructor": "Daniel Kim",
                "topics": ["OWASP Top 10", "XSS", "SQL Injection", "CSRF", "Secure Coding"],
                "prerequisites": ["cs-001"],
                "resources": ["OWASP ZAP", "Burp Suite", "OWASP Web Security Testing Guide"]
            },
            {
                "id": "cs-004",
                "title": "Security Operations and Incident Response",
                "description": "Learn to monitor for, detect, and respond to security incidents.",
                "duration": "15 hours",
                "level": "Intermediate",
                "instructor": "Rachel Green",
                "topics": ["SOC Operations", "SIEM Tools", "Incident Response", "Digital Forensics Basics"],
                "prerequisites": ["cs-001", "cs-002"],
                "resources": ["NIST SP 800-61", "Splunk", "ELK Stack"]
            },
            {
                "id": "cs-005",
                "title": "Ethical Hacking and Penetration Testing",
                "description": "Learn techniques for ethically testing security controls and finding vulnerabilities.",
                "duration": "20 hours",
                "level": "Advanced",
                "instructor": "Jason Chen",
                "topics": ["Reconnaissance", "Vulnerability Scanning", "Exploitation", "Post-Exploitation", "Reporting"],
                "prerequisites": ["cs-001", "cs-002", "cs-003"],
                "resources": ["Kali Linux", "Metasploit", "OSSTMM", "PTES"]
            },
            {
                "id": "cs-006",
                "title": "Cloud Security",
                "description": "Understand security challenges and solutions for cloud environments.",
                "duration": "12 hours",
                "level": "Intermediate",
                "instructor": "Samantha Taylor",
                "topics": ["Cloud Models", "Shared Responsibility", "Identity Management", "Data Protection", "Compliance"],
                "prerequisites": ["cs-001"],
                "resources": ["CSA Guidelines", "AWS/Azure/GCP Security Documentation"]
            },
            {
                "id": "cs-007",
                "title": "Security Governance and Compliance",
                "description": "Learn security governance frameworks, risk management, and compliance requirements.",
                "duration": "10 hours",
                "level": "Intermediate",
                "instructor": "Thomas Wilson",
                "topics": ["Risk Management", "Security Policies", "Compliance Frameworks", "Security Auditing"],
                "prerequisites": ["cs-001"],
                "resources": ["ISO 27001", "NIST CSF", "GDPR", "HIPAA"]
            },
            {
                "id": "cs-008",
                "title": "Cryptography and Secure Communications",
                "description": "Understand cryptographic principles and secure communication protocols.",
                "duration": "12 hours",
                "level": "Intermediate",
                "instructor": "Olivia Martinez",
                "topics": ["Encryption Algorithms", "PKI", "Hashing", "Secure Protocols", "Certificates"],
                "prerequisites": ["cs-001"],
                "resources": ["Cryptographic Libraries", "NIST Guidelines", "OpenSSL"]
            }
        ]

        # Cybersecurity roadmaps
        self.cybersecurity_roadmaps = [
            {
                "id": "cs-roadmap-foundation",
                "title": "Cybersecurity Foundations",
                "description": "Build essential cybersecurity knowledge and skills.",
                "courses": ["cs-001", "cs-002", "cs-007", "cs-008"],
                "total_duration": "44 hours",
                "level": "Beginner to Intermediate"
            },
            {
                "id": "cs-roadmap-offensive",
                "title": "Offensive Security Specialist",
                "description": "Develop skills in ethical hacking and penetration testing.",
                "courses": ["cs-001", "cs-002", "cs-003", "cs-005"],
                "total_duration": "56 hours",
                "level": "Beginner to Advanced"
            },
            {
                "id": "cs-roadmap-defensive",
                "title": "Defensive Security Operations",
                "description": "Master the skills needed for security operations and incident response.",
                "courses": ["cs-001", "cs-002", "cs-004", "cs-008"],
                "total_duration": "49 hours",
                "level": "Beginner to Intermediate"
            },
            {
                "id": "cs-roadmap-cloud",
                "title": "Cloud Security Specialist",
                "description": "Specialize in securing cloud environments and infrastructure.",
                "courses": ["cs-001", "cs-006", "cs-007", "cs-008"],
                "total_duration": "44 hours",
                "level": "Beginner to Intermediate"
            }
        ]

    def suggest_courses(self, track: str, level: str = "all", limit: int = 5) -> str:
        """
        Suggest courses for a specific track based on level.

        Args:
            track (str): The learning track to suggest courses for (python-training, softskills, cybersecurity)
            level (str): The difficulty level (beginner, intermediate, advanced, all)
            limit (int): Maximum number of courses to return

        Returns:
            str: JSON string of suggested courses
        """
        if track not in self.available_tracks:
            return json.dumps({
                "status": "error",
                "message": f"Track '{track}' not found. Available tracks: {', '.join(self.available_tracks)}"
            })

        # Normalize level for comparison
        level = level.lower()
        valid_levels = ["beginner", "intermediate", "advanced", "all"]
        if level not in valid_levels:
            return json.dumps({
                "status": "error",
                "message": f"Invalid level '{level}'. Available levels: {', '.join(valid_levels)}"
            })

        # Get courses for the requested track
        courses = []
        if track == "python-training":
            courses = self.python_courses
        elif track == "softskills":
            courses = self.softskills_courses
        elif track == "cybersecurity":
            courses = self.cybersecurity_courses

        # Filter by level if specified
        if level != "all":
            # Handle the case where level might be included in other text like "All Levels"
            courses = [c for c in courses if level.lower() in c["level"].lower()]

        # Limit the number of courses
        if limit > 0 and limit < len(courses):
            courses = courses[:limit]

        return json.dumps({
            "status": "success",
            "track": track,
            "level": level,
            "count": len(courses),
            "courses": courses
        })

    def suggest_roadmap(self, track: str) -> str:
        """
        Suggest learning roadmaps for a specific track.

        Args:
            track (str): The learning track to suggest roadmaps for (python-training, softskills, cybersecurity)

        Returns:
            str: JSON string of suggested roadmaps with course details
        """
        if track not in self.available_tracks:
            return json.dumps({
                "status": "error",
                "message": f"Track '{track}' not found. Available tracks: {', '.join(self.available_tracks)}"
            })

        # Get roadmaps for the requested track
        roadmaps = []
        courses = []

        if track == "python-training":
            roadmaps = self.python_roadmaps
            courses = self.python_courses
        elif track == "softskills":
            roadmaps = self.softskills_roadmaps
            courses = self.softskills_courses
        elif track == "cybersecurity":
            roadmaps = self.cybersecurity_roadmaps
            courses = self.cybersecurity_courses

        # Create a courses lookup dictionary for easy reference
        courses_dict = {course["id"]: course for course in courses}

        # Enrich roadmaps with detailed course information
        enriched_roadmaps = []
        for roadmap in roadmaps:
            enriched_roadmap = roadmap.copy()
            enriched_roadmap["course_details"] = []

            for course_id in roadmap["courses"]:
                if course_id in courses_dict:
                    enriched_roadmap["course_details"].append(courses_dict[course_id])

            enriched_roadmaps.append(enriched_roadmap)

        return json.dumps({
            "status": "success",
            "track": track,
            "count": len(enriched_roadmaps),
            "roadmaps": enriched_roadmaps
        })

    def get_available_tracks(self) -> str:
        """
        Get a list of all available learning tracks.

        Returns:
            str: JSON string of available learning tracks
        """
        tracks_info = {
            "python-training": {
                "name": "Python Training",
                "description": "Learn Python programming from basics to advanced concepts",
                "courses_count": len(self.python_courses),
                "roadmaps_count": len(self.python_roadmaps)
            },
            "softskills": {
                "name": "Soft Skills",
                "description": "Develop essential professional and interpersonal skills",
                "courses_count": len(self.softskills_courses),
                "roadmaps_count": len(self.softskills_roadmaps)
            },
            "cybersecurity": {
                "name": "Cybersecurity",
                "description": "Master cybersecurity concepts, tools, and best practices",
                "courses_count": len(self.cybersecurity_courses),
                "roadmaps_count": len(self.cybersecurity_roadmaps)
            }
        }

        return json.dumps({
            "status": "success",
            "count": len(self.available_tracks),
            "tracks": tracks_info
        })

    def search_courses(self, query: str, track: str = "all") -> str:
        """
        Search for courses across tracks or within a specific track.

        Args:
            query (str): The search term to look for in course titles and descriptions
            track (str): The specific track to search in, or "all" to search all tracks

        Returns:
            str: JSON string of courses matching the search query
        """
        if track != "all" and track not in self.available_tracks:
            return json.dumps({
                "status": "error",
                "message": f"Track '{track}' not found. Available tracks: all, {', '.join(self.available_tracks)}"
            })

        # Normalize search query
        query = query.lower()

        # Prepare tracks to search in
        all_courses = []
        if track == "all" or track == "python-training":
            all_courses.extend([(c, "python-training") for c in self.python_courses])
        if track == "all" or track == "softskills":
            all_courses.extend([(c, "softskills") for c in self.softskills_courses])
        if track == "all" or track == "cybersecurity":
            all_courses.extend([(c, "cybersecurity") for c in self.cybersecurity_courses])

        # Search for the query in course titles and descriptions
        results = []
        for course, source_track in all_courses:
            if (query in course["title"].lower() or
                query in course["description"].lower() or
                any(query in topic.lower() for topic in course["topics"])):
                course_result = course.copy()
                course_result["track"] = source_track
                results.append(course_result)

        return json.dumps({
            "status": "success",
            "query": query,
            "track": track,
            "count": len(results),
            "courses": results
        })

    def get_course_details(self, course_id: str, track: str) -> str:
        """
        Get detailed information about a specific course.

        Args:
            course_id (str): The ID of the course to retrieve
            track (str): The track the course belongs to

        Returns:
            str: JSON string with detailed course information
        """
        if track not in self.available_tracks:
            return json.dumps({
                "status": "error",
                "message": f"Track '{track}' not found. Available tracks: {', '.join(self.available_tracks)}"
            })

        # Get courses for the specified track
        courses = []
        if track == "python-training":
            courses = self.python_courses
        elif track == "softskills":
            courses = self.softskills_courses
        elif track == "cybersecurity":
            courses = self.cybersecurity_courses

        # Find the requested course
        for course in courses:
            if course["id"] == course_id:
                return json.dumps({
                    "status": "success",
                    "track": track,
                    "course": course
                })

        return json.dumps({
            "status": "error",
            "message": f"Course with ID '{course_id}' not found in the '{track}' track."
        })

    def get_tools(self) -> List[FunctionTool]:
        """
        Returns a list of all teacher tools.

        Returns:
            List[FunctionTool]: A list of teacher-related function tools.
        """
        tools = [
            FunctionTool(self.suggest_courses),
            FunctionTool(self.suggest_roadmap),
            FunctionTool(self.get_available_tracks),
            FunctionTool(self.search_courses),
            FunctionTool(self.get_course_details)
        ]

        return tools

# Create individual function tools for direct use
try:
    teacher_toolkit = TeacherToolkit()
    suggest_courses_tool = FunctionTool(teacher_toolkit.suggest_courses)
    suggest_roadmap_tool = FunctionTool(teacher_toolkit.suggest_roadmap)
    get_available_tracks_tool = FunctionTool(teacher_toolkit.get_available_tracks)
    search_courses_tool = FunctionTool(teacher_toolkit.search_courses)
    get_course_details_tool = FunctionTool(teacher_toolkit.get_course_details)
    print("Teacher toolkit tools initialized successfully")
except Exception as e:
    print(f"Warning: Error initializing teacher toolkit tools: {e}")
    suggest_courses_tool = None
    suggest_roadmap_tool = None
    get_available_tracks_tool = None
    search_courses_tool = None
    get_course_details_tool = None

def test_teacher_toolkit():
    """Test the TeacherToolkit functionality."""
    print("\n===== Testing TeacherToolkit =====")

    try:
        # Initialize the toolkit
        toolkit = TeacherToolkit()

        # Test get_available_tracks
        print("\n1. Testing get_available_tracks:")
        result = json.loads(toolkit.get_available_tracks())
        print(json.dumps(result, indent=2))

        # Test suggest_courses for each track
        for track in toolkit.available_tracks:
            print(f"\n2. Testing suggest_courses for {track}:")
            result = json.loads(toolkit.suggest_courses(track, "all", 3))
            print(json.dumps(result, indent=2))

        # Test suggest_roadmap for each track
        for track in toolkit.available_tracks:
            print(f"\n3. Testing suggest_roadmap for {track}:")
            result = json.loads(toolkit.suggest_roadmap(track))
            # Print just the first roadmap to keep output manageable
            if result["status"] == "success" and len(result["roadmaps"]) > 0:
                result["roadmaps"] = [result["roadmaps"][0]]
            print(json.dumps(result, indent=2))

        # Test search_courses
        print("\n4. Testing search_courses:")
        query = "security"
        result = json.loads(toolkit.search_courses(query))
        print(json.dumps(result, indent=2))

        # Test get_course_details
        print("\n5. Testing get_course_details:")
        if len(toolkit.python_courses) > 0:
            course_id = toolkit.python_courses[0]["id"]
            result = json.loads(toolkit.get_course_details(course_id, "python-training"))
            print(json.dumps(result, indent=2))

    except Exception as e:
        print(f"Error: {e}")

def main():
    """Main function to test the TeacherToolkit."""
    print("===== Teacher Toolkit Tests =====")

    # Test the toolkit
    test_teacher_toolkit()

    print("\n===== All tests completed =====")

if __name__ == "__main__":
    main()
