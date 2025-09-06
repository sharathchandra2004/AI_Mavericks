-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Enable Row Level Security
ALTER DATABASE postgres SET row_security = on;

-- Create candidates table
CREATE TABLE candidates (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  name TEXT NOT NULL,
  email TEXT,
  skills TEXT[],
  gender TEXT,
  experience INTEGER,
  education TEXT,
  parsed_resume JSONB,
  resume_url TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create jobs table
CREATE TABLE jobs (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  title TEXT NOT NULL,
  company TEXT,
  required_skills TEXT[],
  description TEXT,
  experience_required INTEGER,
  location TEXT,
  salary_range TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create recruiter_actions table
CREATE TABLE recruiter_actions (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  recruiter_id UUID NOT NULL,
  candidate_id UUID REFERENCES candidates(id),
  job_id UUID REFERENCES jobs(id),
  action TEXT NOT NULL, -- e.g. override_accept, override_reject, shortlist, interview
  reason TEXT,
  bias_flag BOOLEAN DEFAULT FALSE,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create chat_logs table
CREATE TABLE chat_logs (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID,
  candidate_id UUID REFERENCES candidates(id),
  message TEXT NOT NULL,
  response TEXT,
  sentiment_score FLOAT,
  intent TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create scoring_results table
CREATE TABLE scoring_results (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  candidate_id UUID REFERENCES candidates(id),
  job_id UUID REFERENCES jobs(id),
  overall_score FLOAT,
  skill_match_score FLOAT,
  experience_score FLOAT,
  bias_flags JSONB,
  explanation JSONB,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create diversity_metrics table
CREATE TABLE diversity_metrics (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  job_id UUID REFERENCES jobs(id),
  gender_distribution JSONB,
  experience_distribution JSONB,
  diversity_score FLOAT,
  risk_level TEXT, -- low, medium, high
  calculated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for better performance
CREATE INDEX idx_candidates_skills ON candidates USING GIN(skills);
CREATE INDEX idx_jobs_required_skills ON jobs USING GIN(required_skills);
CREATE INDEX idx_recruiter_actions_candidate_id ON recruiter_actions(candidate_id);
CREATE INDEX idx_recruiter_actions_job_id ON recruiter_actions(job_id);
CREATE INDEX idx_chat_logs_candidate_id ON chat_logs(candidate_id);
CREATE INDEX idx_scoring_results_candidate_job ON scoring_results(candidate_id, job_id);

-- Enable Row Level Security on tables
ALTER TABLE candidates ENABLE ROW LEVEL SECURITY;
ALTER TABLE jobs ENABLE ROW LEVEL SECURITY;
ALTER TABLE recruiter_actions ENABLE ROW LEVEL SECURITY;
ALTER TABLE chat_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE scoring_results ENABLE ROW LEVEL SECURITY;
ALTER TABLE diversity_metrics ENABLE ROW LEVEL SECURITY;

-- Create policies for HR role (full access)
CREATE POLICY "HR can view all candidates" ON candidates
  FOR ALL USING (auth.jwt() ->> 'role' = 'HR');

CREATE POLICY "HR can manage all jobs" ON jobs
  FOR ALL USING (auth.jwt() ->> 'role' = 'HR');

CREATE POLICY "HR can view all actions" ON recruiter_actions
  FOR ALL USING (auth.jwt() ->> 'role' = 'HR');

-- Create policies for Recruiter role (limited access)
CREATE POLICY "Recruiters can view candidates" ON candidates
  FOR SELECT USING (auth.jwt() ->> 'role' IN ('HR', 'Recruiter'));

CREATE POLICY "Recruiters can view jobs" ON jobs
  FOR SELECT USING (auth.jwt() ->> 'role' IN ('HR', 'Recruiter'));

CREATE POLICY "Recruiters can manage their actions" ON recruiter_actions
  FOR ALL USING (
    auth.jwt() ->> 'role' IN ('HR', 'Recruiter') AND
    recruiter_id::text = auth.jwt() ->> 'sub'
  );

-- Policies for chat logs (candidates can only see their own)
CREATE POLICY "Users can view their chat logs" ON chat_logs
  FOR SELECT USING (
    user_id::text = auth.jwt() ->> 'sub' OR
    auth.jwt() ->> 'role' IN ('HR', 'Recruiter')
  );

-- Functions for updated_at timestamps
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Triggers for updated_at
CREATE TRIGGER update_candidates_updated_at BEFORE UPDATE ON candidates
  FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_jobs_updated_at BEFORE UPDATE ON jobs
  FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
