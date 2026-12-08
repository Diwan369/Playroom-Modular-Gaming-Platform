from pathlib import Path
from datetime import date

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from pptx import Presentation
from pptx.dml.color import RGBColor as PptColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches as PptInches, Pt as PptPt


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parent
SCREENSHOTS = ROOT / "screenshots"
OUTPUT = ROOT


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=120, start=120, bottom=120, end=120):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{margin}"))
        if node is None:
            node = OxmlElement(f"w:{margin}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def add_page_field(paragraph):
    run = paragraph.add_run()
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = " PAGE "
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char1)
    run._r.append(instr_text)
    run._r.append(fld_char2)


def configure_word_document(doc):
    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1.25)
    section.right_margin = Inches(1)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.first_line_indent = Inches(0.5)

    for name, size in (("Title", 18), ("Heading 1", 16), ("Heading 2", 14), ("Heading 3", 12)):
        style = styles[name]
        style.font.name = "Times New Roman"
        style.font.size = Pt(size)
        style.font.bold = True
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        style.paragraph_format.keep_with_next = True

    styles["Heading 1"].paragraph_format.space_before = Pt(12)
    styles["Heading 1"].paragraph_format.space_after = Pt(6)
    styles["Heading 2"].paragraph_format.space_before = Pt(10)
    styles["Heading 2"].paragraph_format.space_after = Pt(4)

    for sec in doc.sections:
        footer = sec.footer
        paragraph = footer.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_page_field(paragraph)


def add_title_page(doc, subtitle):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("RAJARSHI JANAK UNIVERSITY")
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Rajarshi Janak University")
    r.bold = True
    r.font.size = Pt(16)

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(subtitle)
    r.bold = True
    r.font.size = Pt(18)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("PLAYROOM — MODULAR GAMING PLATFORM")
    r.bold = True
    r.font.size = Pt(17)

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("Submitted by:\n")
    p.add_run("Diwan Ghimire\nBibhushan Karki\n").bold = True

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("Course: Project I\nCourse Code: HCAPJ-256\nYear/Semester: II/IV\n")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("Submitted to:\nDepartment of Computer Application\n[College Name]\n\n")
    p.add_run("Submitted by: Diwan Ghimire and Bibhushan Karki\n")
    p.add_run(f"Submission date: {date.today().strftime('%B %d, %Y')}")
    doc.add_page_break()


def add_heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Inches(0)
    return p


def add_paragraph(doc, text, bold_lead=None):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Inches(0.5)
    if bold_lead and text.startswith(bold_lead):
        r = p.add_run(bold_lead)
        r.bold = True
        p.add_run(text[len(bold_lead):])
    else:
        p.add_run(text)
    return p


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.first_line_indent = Inches(0)
        p.paragraph_format.left_indent = Inches(0.25)
        p.add_run(item)


def add_numbered(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Number")
        p.paragraph_format.first_line_indent = Inches(0)
        p.paragraph_format.left_indent = Inches(0.25)
        p.add_run(item)


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = header
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_shading(cell, "1F2937")
        set_cell_margins(cell)
        for paragraph in cell.paragraphs:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.first_line_indent = Inches(0)
            for run in paragraph.runs:
                run.bold = True
                run.font.color.rgb = RGBColor(255, 255, 255)
                run.font.size = Pt(10)
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = str(value)
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cells[i])
            for paragraph in cells[i].paragraphs:
                paragraph.paragraph_format.first_line_indent = Inches(0)
                paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
                for run in paragraph.runs:
                    run.font.size = Pt(10)
    if widths:
        for row in table.rows:
            for i, width in enumerate(widths):
                row.cells[i].width = Inches(width)
    doc.add_paragraph()
    return table


def add_figure(doc, image_name, caption, width=6.2):
    path = SCREENSHOTS / image_name
    if path.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Inches(0)
        p.add_run().add_picture(str(path), width=Inches(width))
        c = doc.add_paragraph()
        c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        c.paragraph_format.first_line_indent = Inches(0)
        r = c.add_run(caption)
        r.bold = True


def build_proposal():
    doc = Document()
    configure_word_document(doc)
    add_title_page(doc, "PROJECT PROPOSAL")

    add_heading(doc, "Introduction")
    add_paragraph(doc, "The rapid use of browser-based applications has increased the demand for simple, accessible entertainment platforms that can run without dedicated desktop software. Playroom is proposed as a lightweight Django-based gaming platform that provides a common interface for games, user accounts, saved activity, and future expansion.")
    add_paragraph(doc, "The first application within the platform is Tic-Tac-Toe. It supports local Player versus Player gameplay and Player versus AI gameplay. The system uses a shared Django game application and keeps the rules of each game in a separate package under game/games/. This modular structure allows additional games to be added without recreating the account system.")

    add_heading(doc, "Problem Statement")
    add_paragraph(doc, "Small web-based games are often developed as isolated applications with repeated account, navigation, interface, and data-management code. This makes it difficult to maintain multiple games and confusing for users to move between separate systems. The proposed system addresses this problem by providing one secure platform with reusable account and navigation components, a modular game structure, and account-owned game history.")
    add_paragraph(doc, "The problem is especially relevant for a beginner-level full-stack project: the initial implementation must be understandable, functional, secure, and expandable without introducing unnecessary technologies such as online matchmaking, WebSockets, microservices, or distributed databases.")

    add_heading(doc, "Objectives")
    add_bullets(doc, [
        "Design a responsive browser-based gaming platform using Django.",
        "Implement secure registration, login, logout, profile management, and password change features.",
        "Develop a reusable Tic-Tac-Toe engine independent of Django views.",
        "Support local Player versus Player and Player versus AI modes.",
        "Provide easy, medium, and hard AI difficulty levels using random choices or minimax search.",
        "Store account-owned games and display personal dashboard and history pages.",
        "Create a modular package structure that supports future games.",
        "Use SQLite and built-in Django features to maintain a simple deployment model.",
    ])

    add_heading(doc, "Scope")
    add_paragraph(doc, "The proposed scope includes the games landing page, one implemented Tic-Tac-Toe game, account management, a responsive light and dark interface, server-side game-state validation, SQLite persistence, and automated tests. Players may use the platform anonymously, but only signed-in users receive account-owned saved history.")
    add_heading(doc, "Limitations", level=2)
    add_bullets(doc, [
        "No internet multiplayer, matchmaking, rooms, chat, or WebSockets.",
        "No complex leaderboard, payment system, administrator-driven analytics, or external API.",
        "The AI uses deterministic game search and probability-based difficulty behavior; it is not machine learning.",
        "SQLite is suitable for a small, single-instance deployment and may require migration for large concurrent traffic.",
        "Current testing is primarily focused on logic, account flows, ownership, and state validation.",
    ])

    add_heading(doc, "Methodology")
    add_heading(doc, "Requirement Identification", level=2)
    add_paragraph(doc, "Requirements were identified through the project objective and an inspection of the existing Django project. Functional requirements include account operations, game setup, move validation, turn management, result detection, rematch, history, and responsive themes. Non-functional requirements include data ownership, password security, maintainability, usability, and compatibility with common browsers.")
    add_heading(doc, "Feasibility Study", level=2)
    add_table(doc, ["Area", "Feasibility result"], [
        ("Technical", "Django, Python, HTML, CSS, JavaScript, and SQLite are already available or suitable for a browser application."),
        ("Operational", "The system can run on a standard Windows development environment and does not require a separate database service."),
        ("Economic", "The project uses open-source frameworks and development tools, keeping implementation cost low."),
        ("Schedule", "The project is divided into analysis, design, implementation, testing, documentation, and presentation phases."),
        ("Organizational", "No special organizational infrastructure is required for the initial two-player and account features."),
    ], [1.5, 5.2])

    add_heading(doc, "Related Work / Literature Review")
    add_paragraph(doc, "Modern web applications commonly separate presentation, application logic, and persistence. Django implements this separation with templates, views, models, URL configuration, and an object-relational mapper [1]. The platform follows this convention by keeping Tic-Tac-Toe rules in a pure Python module rather than embedding every rule in a view.")
    add_paragraph(doc, "Tic-Tac-Toe is a well-known finite zero-sum game. Minimax recursively evaluates legal moves, while alternating maximizing and minimizing turns; on a full 3x3 board it can identify all possible outcomes and prevent a human player from winning [2], [3]. Commercial browser platforms and libraries provide stronger graphics and social features, but those capabilities are beyond the proposed student project and would unnecessarily increase complexity.")
    add_paragraph(doc, "Django's built-in authentication system provides password hashing and configurable validators [4]. SQLite is a serverless relational database engine intended for embedded and small-scale applications [5]. These technologies match the project's scope and allow the team to focus on application behavior rather than custom infrastructure.")

    add_heading(doc, "Analysis and Design Tools")
    add_bullets(doc, [
        "Django URL configuration and class/function-based views for request handling.",
        "Django Model for the shared Game record and built-in User model for accounts.",
        "Entity-Relationship and request-flow diagrams for conceptual design.",
        "HTML and CSS wireframes for the responsive interface.",
        "Django test runner and Python unittest assertions for automated verification.",
    ])

    add_heading(doc, "Implementation Tools")
    add_table(doc, ["Layer", "Technology", "Purpose"], [
        ("Front end", "HTML, CSS, vanilla JavaScript", "Responsive pages and board interaction"),
        ("Back end", "Python, Django 5.2", "Views, forms, authentication, validation, and routing"),
        ("Database", "SQLite", "Local data storage and migrations"),
        ("Development", "Visual Studio Code, Django test runner", "Editing, debugging, and verification"),
        ("Presentation", "PowerPoint and screenshots", "Demonstration and defense"),
    ], [1.3, 2.2, 3.3])

    add_heading(doc, "System Development Approach")
    add_paragraph(doc, "The project uses an incremental development approach. Core requirements were implemented first; the shared app, accounts, model, game engine, views, interface, tests, and documentation were then improved in focused iterations. This approach is suitable for a small team because each working increment can be tested before further features are added.")

    add_heading(doc, "Expected Outcome")
    add_bullets(doc, [
        "A complete and usable Playroom platform with one public games library.",
        "Working Player versus Player and Player versus AI Tic-Tac-Toe games.",
        "Secure account registration and profile functionality.",
        "Owner-filtered dashboard and game history.",
        "A responsive light/dark interface.",
        "A clear modular structure ready for future game packages.",
        "Verified Django checks and a passing automated test suite.",
    ])

    add_heading(doc, "Project Schedule")
    add_table(doc, ["Phase", "Planned activity", "Output"], [
        ("1", "Inspection and requirement analysis", "Project scope and architecture"),
        ("2", "Database and account design", "Django models, forms, and account pages"),
        ("3", "Tic-Tac-Toe implementation", "Independent engine and browser game"),
        ("4", "Interface and responsive polish", "Games, dashboard, history, themes"),
        ("5", "Testing and documentation", "Test results and academic report"),
        ("6", "Final presentation", "PPT, screenshots, and defense"),
    ], [0.6, 3.1, 3.1])

    add_heading(doc, "References")
    add_bullets(doc, [
        "[1] Django Software Foundation, “Django documentation,” 2026. [Online]. Available: https://docs.djangoproject.com/",
        "[2] Python Software Foundation, “Python documentation,” 2026. [Online]. Available: https://docs.python.org/",
        "[3] GeeksforGeeks, “Minimax Algorithm in Game Theory,” 2026. [Online]. Available: https://www.geeksforgeeks.org/minimax-algorithm-in-game-theory-set-1-introduction/",
        "[4] Django Software Foundation, “Using the Django authentication system,” 2026. [Online]. Available: https://docs.djangoproject.com/en/5.2/topics/auth/",
        "[5] SQLite Consortium, “SQLite documentation,” 2026. [Online]. Available: https://www.sqlite.org/docs.html",
    ])
    doc.save(OUTPUT / "Rajarshi_Janak_University_Project_Proposal.docx")


def build_final_report():
    doc = Document()
    configure_word_document(doc)
    add_title_page(doc, "FINAL PROJECT REPORT")

    add_heading(doc, "Certificate of Authorship")
    add_paragraph(doc, "This is to certify that the project work entitled “Playroom — Modular Gaming Platform” is the original project work carried out by Diwan Ghimire and Bibhushan Karki for the course Project I (HCAPJ-256). The work has been completed by the students under the academic guidance of [Supervisor Name].")
    add_paragraph(doc, "Student 1: Diwan Ghimire — Signature: __________________  Date: __________")
    add_paragraph(doc, "Student 2: Bibhushan Karki — Signature: __________________  Date: __________")
    doc.add_page_break()

    add_heading(doc, "Approval Sheet")
    add_table(doc, ["Role", "Name", "Signature", "Date"], [
        ("Head / Program Coordinator", "[Name]", "________________", "________"),
        ("Supervisor", "[Name]", "________________", "________"),
        ("Internal Evaluator", "[Name]", "________________", "________"),
        ("External Evaluator", "[Name]", "________________", "________"),
    ], [2.0, 2.0, 1.5, 1.0])
    doc.add_page_break()

    add_heading(doc, "Acknowledgements")
    add_paragraph(doc, "We sincerely thank our supervisor, [Supervisor Name], for guidance and constructive feedback throughout the project. We also thank the Head / Program Coordinator, faculty members, internal and external evaluators, and our families and classmates who supported the work. We acknowledge the open-source Python, Django, and SQLite communities whose documentation and tools enabled this project.")
    doc.add_page_break()

    add_heading(doc, "Abstract")
    add_paragraph(doc, "Playroom is a modular browser-based gaming platform developed using Python, Django 5.2, SQLite, HTML, CSS, and vanilla JavaScript. The platform centralizes navigation and account functionality in a single Django project while keeping individual games in independent packages under the game app. Tic-Tac-Toe is implemented as the first game with local Player versus Player and Player versus AI modes.")
    add_paragraph(doc, "The system uses Django's built-in authentication for registration, login, logout, profile editing, and password changes. The Tic-Tac-Toe engine is independent of views and detects wins and draws using predefined winning lines. Its AI uses random choices for easy mode, mostly random choices with periodic minimax decisions for medium mode, and minimax for hard mode. The hard level is tested to take an available winning move and is designed to search the full state space for optimal play.")
    add_paragraph(doc, "Signed-in users receive account-owned game records, a dashboard, and game history. Server-side endpoints validate legal moves, occupied squares, turn ownership, and AI turns. Security features include Django CSRF protection, password hashing and validators, owner-based record filtering, secure-cookie options for production, and an environment-configured secret key. The project also provides responsive light and dark themes.")
    add_paragraph(doc, "Automated Django tests cover pure rules, AI behavior, page rendering, registration, account ownership, protected history, state retrieval, and malformed move requests. A final Django check and 10-test suite pass, and no pending migration changes are detected.")

    add_heading(doc, "Table of Contents")
    add_table(doc, ["Section", "Description"], [
        ("Front matter", "Certificate, approval, acknowledgements, abstract"),
        ("Chapter I", "Introduction"),
        ("Chapter II", "Related Work / Literature Review"),
        ("Chapter III", "Analysis"),
        ("Chapter IV", "Design"),
        ("Chapter V", "Implementation"),
        ("Chapter VI", "Conclusion and Future Work"),
        ("References", "IEEE bibliography"),
        ("Appendices", "Testing, code structure, and screenshots"),
    ], [1.5, 5.2])

    add_heading(doc, "List of Figures")
    add_table(doc, ["No.", "Figure title"], [
        ("4.1", "Logical system architecture"),
        ("4.2", "Data request flow"),
        ("4.3", "Game state entity"),
        ("5.1", "Platform homepage"),
        ("5.2", "Games library"),
        ("5.3", "Tic-Tac-Toe setup"),
        ("5.4", "Tic-Tac-Toe board"),
        ("5.5", "Dashboard"),
        ("5.6", "Game history"),
    ], [1.0, 5.7])

    add_heading(doc, "List of Tables")
    add_table(doc, ["No.", "Table title"], [
        ("3.1", "Functional requirements"),
        ("3.2", "Feasibility study"),
        ("4.1", "Game model fields"),
        ("4.2", "Main URL endpoints"),
        ("5.1", "Implementation tools"),
        ("5.2", "Test summary"),
    ], [1.0, 5.7])

    add_heading(doc, "List of Abbreviations")
    add_table(doc, ["Abbreviation", "Meaning"], [
        ("AI", "Artificial Intelligence"),
        ("CSS", "Cascading Style Sheets"),
        ("CSRF", "Cross-Site Request Forgery"),
        ("Django", "A Python web framework"),
        ("HTML", "HyperText Markup Language"),
        ("ORM", "Object-Relational Mapper"),
        ("PvP", "Player versus Player"),
        ("PvAI", "Player versus AI"),
        ("SQL", "Structured Query Language"),
        ("UI", "User Interface"),
        ("URL", "Uniform Resource Locator"),
    ], [1.5, 5.2])
    doc.add_page_break()

    add_heading(doc, "Chapter I: Introduction")
    add_heading(doc, "1.1 Introduction", level=2)
    add_paragraph(doc, "Playroom is a small browser-based gaming platform created as a final project for Project I (HCAPJ-256). It provides a shared homepage, games library, account system, dashboard, game history, and Tic-Tac-Toe. The system is intended for general users who want simple local games without installing a desktop application.")
    add_heading(doc, "1.2 Problem Statement", level=2)
    add_paragraph(doc, "Separate implementations for small games commonly duplicate account, navigation, styling, and persistence code. This increases maintenance effort and prevents simple reuse. At the same time, a beginner-friendly project should avoid overengineering. Playroom solves this by using one Django game app, independent packages for game logic, built-in authentication, and SQLite.")
    add_heading(doc, "1.3 Aims and Objectives", level=2)
    add_bullets(doc, [
        "Create a modern, responsive and accessible platform.",
        "Use Django's built-in authentication and password controls.",
        "Implement correct Tic-Tac-Toe state and result management.",
        "Provide random, strategic, and minimax-based AI behavior according to difficulty.",
        "Keep game records and show each signed-in user's data only to that user.",
        "Develop a structure that allows future games to be added with minimal account-system changes.",
    ])
    add_heading(doc, "1.4 Scope", level=2)
    add_paragraph(doc, "The system includes one implemented game, account registration and login, password changing, profile settings, dashboard, history, rematch, anonymous play, and responsive themes. It is intended for local or small-scale use.")
    add_heading(doc, "1.5 Limitations", level=2)
    add_bullets(doc, [
        "No online multiplayer or real-time communication.",
        "No distributed database or large-scale operational infrastructure.",
        "No machine-learning model or training dataset.",
        "No commercial payment or cross-platform mobile application.",
    ])
    add_heading(doc, "1.6 System Development Methodology", level=2)
    add_paragraph(doc, "The project followed an incremental and iterative development methodology. Requirements were established, the architecture was inspected, core models and authentication were implemented, the game engine was separated from views, the interface was added, and tests were run after each major increment.")
    add_heading(doc, "1.7 Report Organization", level=2)
    add_paragraph(doc, "Chapter I introduces the project. Chapter II presents related work and literature. Chapter III describes requirements and analysis. Chapter IV explains system design. Chapter V discusses implementation and testing. Chapter VI gives conclusions and future work.")

    add_heading(doc, "Chapter II: Related Work / Literature Review")
    add_paragraph(doc, "Django is an open-source Python framework that follows a model-template-view architectural style and includes built-in authentication, migration, administration, form, CSRF, and session facilities [1]. For this project, Django provides an appropriate balance between structure and simplicity.")
    add_paragraph(doc, "Minimax is a decision-making algorithm used in zero-sum games. It assumes that one player tries to maximize the score and the opponent tries to minimize it [2]. A Tic-Tac-Toe implementation can evaluate every possible move in a 3x3 state space. The hard mode in this project uses minimax, while easy mode chooses randomly and medium mode combines randomness with minimax.")
    add_paragraph(doc, "SQLite is a compact relational database stored in a local file. It implements SQL transactions and does not require a separate database server [3]. It is suitable for a student project and small deployment. Django's ORM reduces direct SQL and maps the Game model to a database table.")
    add_paragraph(doc, "HTML and CSS provide structure and presentation, while JavaScript is used in the browser to send move requests and update the board. Django also supplies server-side validation; browser JavaScript does not determine winners or control persisted game state.")
    add_paragraph(doc, "Several online game platforms offer advanced features such as social profiles and real-time multiplayer. These features require additional infrastructure and are outside the stated scope. The reviewed approach is therefore intentionally limited to reusable, secure, and beginner-understandable features.")

    add_heading(doc, "Chapter III: Analysis")
    add_heading(doc, "3.1 Requirement Identification", level=2)
    add_table(doc, ["ID", "Requirement", "Category"], [
        ("FR-01", "Register a new account", "Functional"),
        ("FR-02", "Log in and log out", "Functional"),
        ("FR-03", "Edit profile and change password", "Functional"),
        ("FR-04", "Create a Tic-Tac-Toe match", "Functional"),
        ("FR-05", "Switch between PvP and PvAI", "Functional"),
        ("FR-06", "Choose AI difficulty", "Functional"),
        ("FR-07", "Detect win, draw, turn, and invalid moves", "Functional"),
        ("FR-08", "Rematch or start a new game", "Functional"),
        ("FR-09", "View account-owned history", "Functional"),
        ("NFR-01", "Responsive light and dark themes", "Non-functional"),
        ("NFR-02", "Owner-based data protection", "Non-functional"),
        ("NFR-03", "Simple and maintainable structure", "Non-functional"),
        ("NFR-04", "CSRF protection and password hashing", "Non-functional"),
    ], [0.8, 4.5, 1.4])

    add_heading(doc, "3.2 Feasibility Study", level=2)
    add_table(doc, ["Feasibility", "Result"], [
        ("Technical", "Django and Python provide routing, ORM, authentication, templates, and testing. JavaScript and CSS provide a lightweight interface."),
        ("Operational", "The project can run using the Django development server and SQLite."),
        ("Economic", "All primary frameworks and tools are open-source or normally available."),
        ("Schedule", "The scope can be completed in incremental phases."),
        ("Security", "Built-in authentication, password validators, CSRF checks, and owner filters satisfy the initial requirements."),
    ], [1.4, 5.3])

    add_heading(doc, "3.3 Analysis Approach", level=2)
    add_paragraph(doc, "The project follows a modular object-oriented approach. The shared Game model represents persisted game state, while pure functions represent independent Tic-Tac-Toe rules. Django views act as the application boundary and validate external input before changing model state.")

    add_heading(doc, "3.4 Data Flow and Process Description", level=2)
    add_numbered(doc, [
        "The user opens the setup page and submits a game mode, names, symbols, and optional difficulty.",
        "The Django view validates symbols and creates a Game record.",
        "The browser requests the current game state and renders the board.",
        "A player posts a cell index to the server.",
        "The server validates the game status, turn, cell range, and occupied state.",
        "The model calls the rules engine, updates the board and result, and saves the record.",
        "In AI mode, the server separately selects a move through the minimax/random logic.",
        "Signed-in users retrieve only their owned records on dashboard and history pages.",
    ])

    add_heading(doc, "Chapter IV: Design")
    add_heading(doc, "4.1 Logical Architecture", level=2)
    add_paragraph(doc, "The project has one accounts app and one game app. The accounts app handles authentication and profile operations. The game app provides shared platform pages, Game persistence, URL endpoints, and individual game packages. Individual games are contained below game/games/, beginning with game/games/tictactoe/.")
    add_table(doc, ["Component", "Responsibility"], [
        ("accounts", "Registration, login, logout, profile, password change"),
        ("game", "Home, library, setup, history, dashboard data, shared Game model"),
        ("game/games/tictactoe", "Pure board rules and AI"),
        ("templates", "Django HTML presentation"),
        ("static", "CSS, JavaScript, theme behavior"),
        ("tictactoe_project", "Global settings and root URL configuration"),
    ], [2.0, 4.7])

    add_heading(doc, "4.2 Database Design", level=2)
    add_table(doc, ["Field", "Type", "Purpose"], [
        ("id", "Primary key", "Unique game identifier"),
        ("mode", "CharField", "PvP or PvAI"),
        ("ai_level", "CharField", "Easy, medium, or hard"),
        ("player1_name / player2_name", "CharField", "Displayed player names"),
        ("player1_symbol / player2_symbol", "CharField", "Board symbols"),
        ("player flags", "BooleanField", "Identify AI-controlled player"),
        ("board", "JSONField", "Nine-cell board"),
        ("turn", "PositiveSmallIntegerField", "Current turn: 1 or 2"),
        ("status", "CharField", "Playing, won, or draw"),
        ("winner", "PositiveSmallIntegerField", "Winner value or 0"),
        ("created_at", "DateTimeField", "Creation time"),
        ("owner", "ForeignKey", "Optional account owner"),
    ], [2.2, 1.7, 2.8])

    add_heading(doc, "4.3 Main URL Design", level=2)
    add_table(doc, ["URL", "Purpose"], [
        ("/", "Platform homepage"),
        ("/games/", "Games library"),
        ("/games/tictactoe/new/", "Game setup"),
        ("/game/<id>/", "Game board"),
        ("/game/<id>/move/", "Human move endpoint"),
        ("/game/<id>/ai/", "AI move endpoint"),
        ("/accounts/register/", "Registration"),
        ("/accounts/dashboard/", "User dashboard"),
        ("/history/", "Account game history"),
    ], [2.7, 4.0])

    add_heading(doc, "4.4 Tic-Tac-Toe Rules Design", level=2)
    add_paragraph(doc, "The board is represented as a list of nine integers: 0 means empty, 1 means player one, and 2 means player two. The engine checks eight winning lines. Winner and line values are returned to the model and browser so that server state and visual highlighting agree.")

    add_heading(doc, "4.5 AI Design", level=2)
    add_bullets(doc, [
        "Easy: select a random available square.",
        "Medium: use a random move 40% of the time and minimax otherwise.",
        "Hard: search the game tree to return an optimal or unbeatable move.",
    ])
    add_paragraph(doc, "The AI is rule-based rather than a trained machine-learning model. It does not require a dataset, model training, or a prediction service.")

    add_heading(doc, "4.6 Interface Design", level=2)
    add_paragraph(doc, "The interface uses cards, clear headings, consistent navigation, large board squares, accessible labels, password visibility controls, and responsive CSS. A persistent theme setting allows the user to switch between polished light and dark modes.")

    add_heading(doc, "Chapter V: Implementation")
    add_heading(doc, "5.1 Technology Implementation", level=2)
    add_table(doc, ["Tool", "Version / role"], [
        ("Python", "3.14 development environment"),
        ("Django", "5.2.x"),
        ("SQLite", "Built-in Django database"),
        ("HTML/CSS", "Responsive presentation"),
        ("JavaScript", "Browser board state and requests"),
        ("python-pptx/python-docx", "Academic document generation"),
    ], [2.2, 4.5])

    add_heading(doc, "5.2 Account Implementation", level=2)
    add_paragraph(doc, "The accounts app uses Django's UserCreationForm-based registration form, LoginView, LogoutView, ProfileForm, PasswordChangeView, and password validators. Show/hide controls are added to password inputs while Django continues to validate and hash passwords.")

    add_heading(doc, "5.3 Game Implementation", level=2)
    add_paragraph(doc, "The setup view creates a Game and redirects to its play page. Move and AI endpoints return JSON state. The play page loads state with JavaScript and disables occupied or out-of-turn squares. The model raises an error for illegal model-level moves and the endpoint also returns validation errors.")

    add_heading(doc, "5.4 Security Implementation", level=2)
    add_bullets(doc, [
        "Passwords are hashed using Django authentication rather than stored as plain text.",
        "Django password validators check similarity, length, common words, and numeric-only passwords.",
        "POST operations use CSRF protection.",
        "The server validates every human move.",
        "Game records are filtered by owner for signed-in history and play requests.",
        "Anonymous games remain accessible only through their public game route and are not attached to an account.",
        "Production mode requires DJANGO_SECRET_KEY and enables secure cookies.",
    ])

    add_heading(doc, "5.5 Database and Migration", level=2)
    add_paragraph(doc, "The database is configured as BASE_DIR / 'db.sqlite3'. Django migrations create and modify the schema. Existing migrations were checked before the final implementation, and the last migration check reported no pending model changes.")

    add_heading(doc, "5.6 Testing", level=2)
    add_table(doc, ["Test area", "Coverage"], [
        ("Logic", "Win detection, winning line, winning AI move, full board"),
        ("Platform", "Home, library, setup, login, registration rendering"),
        ("Accounts", "Registration, login protection, dashboard and history"),
        ("Ownership", "Users cannot open or retrieve another user's game"),
        ("State", "Board state and malformed JSON move validation"),
        ("Django", "System check and migration drift"),
    ], [1.7, 5.0])
    add_paragraph(doc, "The final local verification reported 10 tests passing, no system-check issues, and no pending migrations.")

    add_heading(doc, "5.7 User Interface Screens")
    add_figure(doc, "01_homepage.png", "Figure 5.1: Platform homepage")
    add_figure(doc, "02_games_library.png", "Figure 5.2: Games library")
    add_figure(doc, "03_game_setup.png", "Figure 5.3: Tic-Tac-Toe setup")
    add_figure(doc, "04_tic_tac_toe.png", "Figure 5.4: Tic-Tac-Toe board")
    add_figure(doc, "06_dashboard.png", "Figure 5.5: User dashboard")
    add_figure(doc, "07_game_history.png", "Figure 5.6: Game history")

    add_heading(doc, "Chapter VI: Conclusion and Future Work")
    add_heading(doc, "6.1 Conclusion", level=2)
    add_paragraph(doc, "The project successfully demonstrates a modular Django gaming platform. Tic-Tac-Toe is playable in local PvP and PvAI modes, and account-owned history, profile settings, password controls, responsive themes, and server-side validation are functional. The implementation follows a simple and understandable architecture while providing an extension point for future games.")
    add_heading(doc, "6.2 Future Work", level=2)
    add_bullets(doc, [
        "Add another independent game package below game/games/.",
        "Add automated browser end-to-end tests.",
        "Improve accessibility, keyboard navigation, and screen-reader testing.",
        "Add optional profile avatars or user preferences.",
        "Add database backup automation for production use.",
        "Introduce online multiplayer only when real-time infrastructure becomes a stated requirement.",
    ])

    add_heading(doc, "References")
    add_bullets(doc, [
        "[1] Django Software Foundation, “Django documentation,” 2026. [Online]. Available: https://docs.djangoproject.com/",
        "[2] Python Software Foundation, “Python documentation,” 2026. [Online]. Available: https://docs.python.org/",
        "[3] SQLite Consortium, “SQLite documentation,” 2026. [Online]. Available: https://www.sqlite.org/docs.html",
        "[4] Django Software Foundation, “Authentication in Django,” 2026. [Online]. Available: https://docs.djangoproject.com/en/5.2/topics/auth/",
        "[5] Mozilla Developer Network, “Cross-site request forgery prevention,” 2026. [Online]. Available: https://developer.mozilla.org/",
        "[6] World Wide Web Consortium, “Web Content Accessibility Guidelines,” 2026. [Online]. Available: https://www.w3.org/WAI/WCAG22/quickref/",
    ])

    add_heading(doc, "Appendix A: Project Structure")
    add_paragraph(doc, "accounts/ — authentication app, forms, URLs, and account views")
    add_paragraph(doc, "game/ — shared platform app, models, views, and URL routing")
    add_paragraph(doc, "game/games/tictactoe/ — pure Tic-Tac-Toe rules and AI")
    add_paragraph(doc, "templates/ — HTML templates")
    add_paragraph(doc, "static/ — CSS and JavaScript")
    add_paragraph(doc, "presentation/screenshots/ — screenshots used in the report and presentation")

    add_heading(doc, "Appendix B: Verification Commands")
    add_table(doc, ["Command", "Purpose"], [
        ("python manage.py check", "Run Django system checks"),
        ("python manage.py test", "Run the automated test suite"),
        ("python manage.py makemigrations --check --dry-run", "Detect pending model migrations"),
        ("python manage.py runserver", "Start the local development server"),
    ], [3.2, 3.5])

    add_heading(doc, "Appendix C: Raw Test Summary")
    add_paragraph(doc, "System check: no issues. Test suite: 10 tests, 10 successful. Migration check: no changes detected.")

    doc.save(OUTPUT / "Rajarshi_Janak_University_Final_Project_Report.docx")


def ppt_text(slide, text, size=20, color=(240, 244, 248), bold=False):
    box = slide.shapes.add_textbox(PptInches(0.8), PptInches(1.5), PptInches(11.8), PptInches(5.5))
    tf = box.text_frame
    tf.word_wrap = True
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line.strip()
        p.font.size = PptPt(size)
        p.font.name = "Aptos"
        p.font.bold = bold
        p.font.color.rgb = PptColor(*color)
    return box


def add_ppt_title(slide, title, subtitle=None):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = PptColor(11, 18, 32)
    title_box = slide.shapes.add_textbox(PptInches(0.8), PptInches(0.45), PptInches(11.7), PptInches(0.8))
    p = title_box.text_frame.paragraphs[0]
    p.text = title
    p.font.size = PptPt(28)
    p.font.bold = True
    p.font.name = "Aptos"
    p.font.color.rgb = PptColor(249, 250, 251)
    if subtitle:
        sub = slide.shapes.add_textbox(PptInches(0.82), PptInches(1.15), PptInches(11.5), PptInches(0.35))
        p = sub.text_frame.paragraphs[0]
        p.text = subtitle
        p.font.size = PptPt(12)
        p.font.name = "Aptos"
        p.font.color.rgb = PptColor(56, 189, 248)


def add_ppt_bullets(slide, items, left=0.9, top=1.55, width=11.7, height=5.2, size=22):
    box = slide.shapes.add_textbox(PptInches(left), PptInches(top), PptInches(width), PptInches(height))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.level = 0
        p.font.size = PptPt(size)
        p.font.name = "Aptos"
        p.font.color.rgb = PptColor(240, 244, 248)
        p.space_after = PptPt(12)


def add_ppt_image(slide, filename, left, top, width, height):
    path = SCREENSHOTS / filename
    slide.shapes.add_picture(str(path), PptInches(left), PptInches(top), PptInches(width), PptInches(height))


def build_ppt():
    prs = Presentation()
    prs.slide_width = PptInches(13.333)
    prs.slide_height = PptInches(7.5)
    blank = prs.slide_layouts[6]

    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = PptColor(11, 18, 32)
    accent = slide.shapes.add_shape(1, PptInches(0), PptInches(0), PptInches(13.333), PptInches(0.12))
    accent.fill.solid()
    accent.fill.fore_color.rgb = PptColor(56, 189, 248)
    accent.line.fill.background()
    title = slide.shapes.add_textbox(PptInches(0.9), PptInches(2.2), PptInches(11.5), PptInches(1.2))
    p = title.text_frame.paragraphs[0]
    p.text = "PLAYROOM"
    p.font.size = PptPt(44)
    p.font.bold = True
    p.font.color.rgb = PptColor(249, 250, 251)
    p.alignment = PP_ALIGN.CENTER
    sub = slide.shapes.add_textbox(PptInches(1.2), PptInches(3.35), PptInches(10.9), PptInches(0.9))
    p = sub.text_frame.paragraphs[0]
    p.text = "Modular Gaming Platform"
    p.font.size = PptPt(28)
    p.font.color.rgb = PptColor(56, 189, 248)
    p.alignment = PP_ALIGN.CENTER
    authors = slide.shapes.add_textbox(PptInches(1.2), PptInches(4.55), PptInches(10.9), PptInches(1.0))
    p = authors.text_frame.paragraphs[0]
    p.text = "Diwan Ghimire  |  Bibhushan Karki\nProject I — HCAPJ-256"
    p.font.size = PptPt(18)
    p.font.color.rgb = PptColor(203, 213, 225)
    p.alignment = PP_ALIGN.CENTER

    slide = prs.slides.add_slide(blank)
    add_ppt_title(slide, "Project Overview", "Problem, objective, and proposed solution")
    add_ppt_bullets(slide, [
        "Browser-based gaming platform built with Django.",
        "One shared game app with independent game packages.",
        "Tic-Tac-Toe is the first implemented game.",
        "Supports Player vs Player and Player vs AI.",
        "Includes accounts, dashboard, history, responsive themes.",
        "Intentionally excludes multiplayer, matchmaking, and microservices.",
    ])

    slide = prs.slides.add_slide(blank)
    add_ppt_title(slide, "Problem and Objectives", "Why the project exists")
    add_ppt_bullets(slide, [
        "Problem: isolated game projects duplicate authentication and navigation.",
        "Objective: one usable platform with reusable components.",
        "Objective: independent rules and AI for each future game.",
        "Objective: secure account-owned history.",
        "Objective: beginner-friendly architecture and deployment.",
    ])

    slide = prs.slides.add_slide(blank)
    add_ppt_title(slide, "Scope and Limitations", "Defined for a practical first phase")
    add_ppt_bullets(slide, [
        "Account registration, login, logout, profile, password change.",
        "Tic-Tac-Toe setup, PvP, PvAI, rematch, and history.",
        "SQLite database and responsive light/dark interface.",
        "No online multiplayer, WebSockets, rooms, or matchmaking.",
        "No leaderboard, payment, external API, or machine-learning model.",
    ])

    slide = prs.slides.add_slide(blank)
    add_ppt_title(slide, "Methodology and Feasibility", "Incremental development")
    add_ppt_bullets(slide, [
        "Requirement inspection and existing-code review.",
        "Database and account design.",
        "Independent engine implementation.",
        "Views, UI, security, and owner filtering.",
        "Automated tests and presentation preparation.",
        "Technical: feasible with Django and SQLite.",
        "Operational and economic feasibility: low infrastructure cost.",
    ], size=20)

    slide = prs.slides.add_slide(blank)
    add_ppt_title(slide, "System Architecture", "One modular Django project")
    add_ppt_bullets(slide, [
        "accounts/",
        "  registration, login, logout, profile, password change",
        "game/",
        "  homepage, library, setup, history, Game model",
        "game/games/tictactoe/",
        "  winner detection, draw detection, minimax AI",
        "templates/ and static/",
        "  HTML, CSS, JavaScript",
    ], size=20)

    slide = prs.slides.add_slide(blank)
    add_ppt_title(slide, "Technology Stack", "Simple and suitable tools")
    add_ppt_bullets(slide, [
        "Python 3.14",
        "Django 5.2",
        "SQLite",
        "HTML and CSS",
        "Vanilla JavaScript",
        "Django built-in authentication",
    ])

    slide = prs.slides.add_slide(blank)
    add_ppt_title(slide, "Request and Data Flow", "Browser to database and back")
    add_ppt_bullets(slide, [
        "1. Setup view creates a Game record.",
        "2. Browser requests the board state.",
        "3. Move or AI endpoint receives a POST request.",
        "4. Server validates turn, status, range, and occupancy.",
        "5. Rules engine updates winner or draw.",
        "6. Django saves JSON board state.",
        "7. Browser renders the updated board.",
    ], size=20)

    slide = prs.slides.add_slide(blank)
    add_ppt_title(slide, "Tic-Tac-Toe Engine", "Independent rules and AI")
    add_ppt_bullets(slide, [
        "Board: nine integers — 0 empty, 1 player one, 2 player two.",
        "Eight winning lines checked independently.",
        "Easy: random legal move.",
        "Medium: 40% random, otherwise minimax.",
        "Hard: full minimax game-tree search.",
        "Not machine learning: no training data or prediction model.",
    ])

    slide = prs.slides.add_slide(blank)
    add_ppt_title(slide, "Database and Account Design", "SQLite and Django User")
    add_ppt_bullets(slide, [
        "Game fields: mode, players, symbols, board, turn, status, winner, time.",
        "Optional owner ForeignKey links games to Django users.",
        "Dashboard and history filter by owner.",
        "Password hashing and validators provided by Django.",
        "Production mode uses environment secret key and secure cookies.",
    ])

    slide = prs.slides.add_slide(blank)
    add_ppt_title(slide, "Interface Demonstration", "Platform homepage")
    add_ppt_image(slide, "01_homepage.png", 0.8, 1.45, 11.75, 5.5)

    slide = prs.slides.add_slide(blank)
    add_ppt_title(slide, "Games Library", "Only implemented games are advertised")
    add_ppt_image(slide, "02_games_library.png", 0.8, 1.45, 11.75, 5.5)

    slide = prs.slides.add_slide(blank)
    add_ppt_title(slide, "Tic-Tac-Toe Setup", "PvP or PvAI and difficulty")
    add_ppt_image(slide, "09_ai_setup.png", 1.05, 1.45, 11.2, 5.5)

    slide = prs.slides.add_slide(blank)
    add_ppt_title(slide, "Gameplay and Result", "Server-controlled state")
    add_ppt_image(slide, "04_tic_tac_toe.png", 1.25, 1.45, 10.8, 5.5)

    slide = prs.slides.add_slide(blank)
    add_ppt_title(slide, "Account Dashboard", "Personal progress and recent games")
    add_ppt_image(slide, "06_dashboard.png", 0.8, 1.45, 11.75, 5.5)

    slide = prs.slides.add_slide(blank)
    add_ppt_title(slide, "Testing and Verification", "Source-grounded final result")
    add_ppt_bullets(slide, [
        "Django system check: no issues.",
        "Automated test suite: 10 tests passed.",
        "Migration check: no pending changes.",
        "Coverage: engine, win/draw, AI, registration, ownership, history, and malformed input.",
        "Temporary presentation account and data were removed.",
    ])

    slide = prs.slides.add_slide(blank)
    add_ppt_title(slide, "Security and Limitations", "What is implemented")
    add_ppt_bullets(slide, [
        "Password hashing and Django validators.",
        "Show/hide password controls.",
        "CSRF-protected POST endpoints.",
        "Server-side move and ownership validation.",
        "SQLite and single-instance scope.",
        "No real-time multiplayer or distributed infrastructure.",
    ])

    slide = prs.slides.add_slide(blank)
    add_ppt_title(slide, "Future Enhancements", "Realistic next steps")
    add_ppt_bullets(slide, [
        "Add a second game package under game/games/.",
        "Add browser end-to-end tests.",
        "Improve accessibility and keyboard support.",
        "Improve backup and deployment automation.",
        "Expand optional profile features.",
        "Add online multiplayer only if the scope changes.",
    ])

    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = PptColor(11, 18, 32)
    title = slide.shapes.add_textbox(PptInches(1), PptInches(2.2), PptInches(11.3), PptInches(1.1))
    p = title.text_frame.paragraphs[0]
    p.text = "Conclusion"
    p.font.size = PptPt(38)
    p.font.bold = True
    p.font.color.rgb = PptColor(249, 250, 251)
    p.alignment = PP_ALIGN.CENTER
    sub = slide.shapes.add_textbox(PptInches(1.2), PptInches(3.45), PptInches(10.9), PptInches(1.4))
    p = sub.text_frame.paragraphs[0]
    p.text = "Playroom provides a secure, modular, and expandable foundation\nfor a beginner-friendly Django gaming platform."
    p.font.size = PptPt(24)
    p.font.color.rgb = PptColor(56, 189, 248)
    p.alignment = PP_ALIGN.CENTER
    thanks = slide.shapes.add_textbox(PptInches(1.2), PptInches(5.25), PptInches(10.9), PptInches(0.7))
    p = thanks.text_frame.paragraphs[0]
    p.text = "Thank you — Questions and Discussion"
    p.font.size = PptPt(20)
    p.font.color.rgb = PptColor(203, 213, 225)
    p.alignment = PP_ALIGN.CENTER

    prs.save(OUTPUT / "Playroom_Project_Presentation.pptx")


if __name__ == "__main__":
    build_proposal()
    build_final_report()
    build_ppt()
    print("Generated:")
    print(OUTPUT / "Rajarshi_Janak_University_Project_Proposal.docx")
    print(OUTPUT / "Rajarshi_Janak_University_Final_Project_Report.docx")
    print(OUTPUT / "Playroom_Project_Presentation.pptx")
