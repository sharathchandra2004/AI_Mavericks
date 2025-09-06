-- Insert dummy candidates with diverse profiles
INSERT INTO candidates (id, name, email, skills, gender, experience, education, parsed_resume, resume_url) VALUES
(
  uuid_generate_v4(),
  'Sarah Chen',
  'sarah.chen@email.com',
  ARRAY['Python', 'Machine Learning', 'TensorFlow', 'Data Analysis', 'SQL'],
  'Female',
  5,
  'MS Computer Science - Stanford University',
  '{"summary": "Experienced ML engineer with 5 years in tech", "projects": ["Recommendation System", "Fraud Detection"], "certifications": ["AWS ML Specialty"]}'::jsonb,
  'https://example.com/resumes/sarah_chen.pdf'
),
(
  uuid_generate_v4(),
  'Marcus Johnson',
  'marcus.johnson@email.com',
  ARRAY['JavaScript', 'React', 'Node.js', 'TypeScript', 'AWS'],
  'Male',
  3,
  'BS Software Engineering - UC Berkeley',
  '{"summary": "Full-stack developer passionate about user experience", "projects": ["E-commerce Platform", "Social Media App"], "certifications": ["AWS Solutions Architect"]}'::jsonb,
  'https://example.com/resumes/marcus_johnson.pdf'
),
(
  uuid_generate_v4(),
  'Priya Patel',
  'priya.patel@email.com',
  ARRAY['Java', 'Spring Boot', 'Microservices', 'Docker', 'Kubernetes'],
  'Female',
  7,
  'MS Software Engineering - MIT',
  '{"summary": "Senior backend engineer with expertise in distributed systems", "projects": ["Payment Gateway", "Microservices Architecture"], "certifications": ["Oracle Java Certified", "Kubernetes Administrator"]}'::jsonb,
  'https://example.com/resumes/priya_patel.pdf'
),
(
  uuid_generate_v4(),
  'Alex Rivera',
  'alex.rivera@email.com',
  ARRAY['Python', 'Django', 'PostgreSQL', 'Redis', 'GraphQL'],
  'Non-binary',
  4,
  'BS Computer Science - Carnegie Mellon',
  '{"summary": "Backend developer with strong database design skills", "projects": ["API Gateway", "Real-time Analytics"], "certifications": ["PostgreSQL Professional"]}'::jsonb,
  'https://example.com/resumes/alex_rivera.pdf'
),
(
  uuid_generate_v4(),
  'David Kim',
  'david.kim@email.com',
  ARRAY['C++', 'System Design', 'Linux', 'Performance Optimization', 'Distributed Systems'],
  'Male',
  8,
  'PhD Computer Science - Caltech',
  '{"summary": "Systems engineer with deep expertise in performance optimization", "projects": ["High-Frequency Trading System", "Distributed Cache"], "certifications": ["Linux Professional Institute"]}'::jsonb,
  'https://example.com/resumes/david_kim.pdf'
);

-- Insert dummy jobs
INSERT INTO jobs (id, title, company, required_skills, description, experience_required, location, salary_range) VALUES
(
  uuid_generate_v4(),
  'Senior Machine Learning Engineer',
  'TechCorp Inc',
  ARRAY['Python', 'Machine Learning', 'TensorFlow', 'PyTorch', 'SQL'],
  'We are looking for a Senior ML Engineer to join our AI team and build next-generation recommendation systems.',
  4,
  'San Francisco, CA',
  '$150,000 - $200,000'
),
(
  uuid_generate_v4(),
  'Full Stack Developer',
  'StartupXYZ',
  ARRAY['JavaScript', 'React', 'Node.js', 'PostgreSQL', 'AWS'],
  'Join our fast-growing startup to build scalable web applications that serve millions of users.',
  2,
  'Remote',
  '$120,000 - $160,000'
),
(
  uuid_generate_v4(),
  'Backend Engineer',
  'Enterprise Solutions Ltd',
  ARRAY['Java', 'Spring Boot', 'Microservices', 'Docker', 'Kubernetes'],
  'Build robust backend systems for our enterprise clients using modern Java technologies.',
  5,
  'New York, NY',
  '$140,000 - $180,000'
);

-- Insert dummy recruiter actions
INSERT INTO recruiter_actions (id, recruiter_id, candidate_id, job_id, action, reason, bias_flag) VALUES
(
  uuid_generate_v4(),
  uuid_generate_v4(),
  (SELECT id FROM candidates WHERE name = 'Sarah Chen'),
  (SELECT id FROM jobs WHERE title = 'Senior Machine Learning Engineer'),
  'shortlist',
  'Strong ML background and relevant experience',
  FALSE
),
(
  uuid_generate_v4(),
  uuid_generate_v4(),
  (SELECT id FROM candidates WHERE name = 'Marcus Johnson'),
  (SELECT id FROM jobs WHERE title = 'Full Stack Developer'),
  'interview',
  'Good full-stack skills, fits startup culture',
  FALSE
),
(
  uuid_generate_v4(),
  uuid_generate_v4(),
  (SELECT id FROM candidates WHERE name = 'Priya Patel'),
  (SELECT id FROM jobs WHERE title = 'Backend Engineer'),
  'override_accept',
  'Exceptional backend skills despite being overqualified',
  TRUE
),
(
  uuid_generate_v4(),
  uuid_generate_v4(),
  (SELECT id FROM candidates WHERE name = 'David Kim'),
  (SELECT id FROM jobs WHERE title = 'Senior Machine Learning Engineer'),
  'override_reject',
  'Too focused on systems, not enough ML experience',
  TRUE
),
(
  uuid_generate_v4(),
  uuid_generate_v4(),
  (SELECT id FROM candidates WHERE name = 'Alex Rivera'),
  (SELECT id FROM jobs WHERE title = 'Full Stack Developer'),
  'shortlist',
  'Strong backend skills, can learn frontend quickly',
  FALSE
);

-- Insert dummy chat logs with mixed sentiment
INSERT INTO chat_logs (id, user_id, candidate_id, message, response, sentiment_score, intent) VALUES
(
  uuid_generate_v4(),
  (SELECT id FROM candidates WHERE name = 'Sarah Chen'),
  (SELECT id FROM candidates WHERE name = 'Sarah Chen'),
  'Hi, I wanted to check on the status of my application for the ML Engineer position.',
  'Hello Sarah! Your application is currently under review by our technical team. We should have an update for you within the next 3-5 business days.',
  0.7,
  'status_inquiry'
),
(
  uuid_generate_v4(),
  (SELECT id FROM candidates WHERE name = 'Marcus Johnson'),
  (SELECT id FROM candidates WHERE name = 'Marcus Johnson'),
  'I''m really excited about this opportunity and would love to learn more about the team culture.',
  'That''s great to hear! Our team values collaboration and innovation. We have a very inclusive culture where everyone''s ideas are valued.',
  0.9,
  'culture_inquiry'
),
(
  uuid_generate_v4(),
  (SELECT id FROM candidates WHERE name = 'Priya Patel'),
  (SELECT id FROM candidates WHERE name = 'Priya Patel'),
  'I haven''t heard back in 2 weeks. Is my application still being considered?',
  'I apologize for the delay. Let me check with the hiring team and get back to you with an update by tomorrow.',
  -0.2,
  'complaint'
),
(
  uuid_generate_v4(),
  (SELECT id FROM candidates WHERE name = 'David Kim'),
  (SELECT id FROM candidates WHERE name = 'David Kim'),
  'Thank you for the interview opportunity. When can I expect to hear about next steps?',
  'Thank you for your time today! The team was impressed with your technical skills. We''ll be in touch with next steps within a week.',
  0.8,
  'follow_up'
),
(
  uuid_generate_v4(),
  (SELECT id FROM candidates WHERE name = 'Alex Rivera'),
  (SELECT id FROM candidates WHERE name = 'Alex Rivera'),
  'I''m disappointed that I didn''t move forward. Could you provide feedback on my interview?',
  'I understand your disappointment. While your technical skills were strong, we decided to move forward with candidates who had more direct experience with our tech stack.',
  -0.5,
  'feedback_request'
);

-- Insert dummy scoring results
INSERT INTO scoring_results (id, candidate_id, job_id, overall_score, skill_match_score, experience_score, bias_flags, explanation) VALUES
(
  uuid_generate_v4(),
  (SELECT id FROM candidates WHERE name = 'Sarah Chen'),
  (SELECT id FROM jobs WHERE title = 'Senior Machine Learning Engineer'),
  0.92,
  0.95,
  0.88,
  '{"gender_bias": false, "experience_bias": false, "education_bias": false}'::jsonb,
  '{"top_skills": ["Python", "Machine Learning", "TensorFlow"], "missing_skills": ["PyTorch"], "experience_match": "Excellent fit with 5 years experience"}'::jsonb
),
(
  uuid_generate_v4(),
  (SELECT id FROM candidates WHERE name = 'Marcus Johnson'),
  (SELECT id FROM jobs WHERE title = 'Full Stack Developer'),
  0.85,
  0.88,
  0.82,
  '{"gender_bias": false, "experience_bias": false, "education_bias": false}'::jsonb,
  '{"top_skills": ["JavaScript", "React", "Node.js"], "missing_skills": ["PostgreSQL"], "experience_match": "Good fit with 3 years experience"}'::jsonb
),
(
  uuid_generate_v4(),
  (SELECT id FROM candidates WHERE name = 'Priya Patel'),
  (SELECT id FROM jobs WHERE title = 'Backend Engineer'),
  0.94,
  0.96,
  0.92,
  '{"gender_bias": false, "experience_bias": true, "education_bias": false}'::jsonb,
  '{"top_skills": ["Java", "Spring Boot", "Microservices", "Docker", "Kubernetes"], "missing_skills": [], "experience_match": "Overqualified with 7 years experience"}'::jsonb
);

-- Insert dummy diversity metrics
INSERT INTO diversity_metrics (id, job_id, gender_distribution, experience_distribution, diversity_score, risk_level) VALUES
(
  uuid_generate_v4(),
  (SELECT id FROM jobs WHERE title = 'Senior Machine Learning Engineer'),
  '{"Male": 0.6, "Female": 0.3, "Non-binary": 0.1}'::jsonb,
  '{"0-2 years": 0.1, "3-5 years": 0.4, "6+ years": 0.5}'::jsonb,
  0.72,
  'medium'
),
(
  uuid_generate_v4(),
  (SELECT id FROM jobs WHERE title = 'Full Stack Developer'),
  '{"Male": 0.7, "Female": 0.25, "Non-binary": 0.05}'::jsonb,
  '{"0-2 years": 0.3, "3-5 years": 0.5, "6+ years": 0.2}'::jsonb,
  0.65,
  'high'
),
(
  uuid_generate_v4(),
  (SELECT id FROM jobs WHERE title = 'Backend Engineer'),
  '{"Male": 0.5, "Female": 0.4, "Non-binary": 0.1}'::jsonb,
  '{"0-2 years": 0.2, "3-5 years": 0.3, "6+ years": 0.5}'::jsonb,
  0.78,
  'low'
);
