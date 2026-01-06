def calculate_match(candidate, job):
    # Skill match
    candidate_skills = set(candidate.skills.all())
    job_skills = set(job.required_skills.all())
    if not job_skills:
        skill_score = 0
    else:
        matched_skills = len(candidate_skills & job_skills)
        total_required_skills = len(job_skills)
        skill_score = (matched_skills / total_required_skills) * 70  # 70% weight

    # Experience match
    experience_score = min(candidate.experience / job.required_experience, 1) * 30  # 30% weight

    total_score = skill_score + experience_score
    return total_score
