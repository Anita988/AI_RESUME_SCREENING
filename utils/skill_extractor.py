def extract_skills(text):

    skills_db = [
        "python","java","sql","flask","django",
        "machine learning","data analysis",
        "html","css","javascript",
        "pandas","numpy","tensorflow"
    ]

    text = text.lower()

    found = []

    for skill in skills_db:
        if skill in text:
            found.append(skill)

    return found