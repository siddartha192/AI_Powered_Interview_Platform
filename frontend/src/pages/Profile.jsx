import { useEffect, useState } from "react";
import api from "../api/axios";
import { useAuth } from "../context/AuthContext";

const emptyEducation = {
  degree: "",
  institution: "",
  field_of_study: "",
  start_year: "",
  end_year: "",
  grade: "",
  graduation_year: "",
  cgpa: "",
};

const emptyExperience = {
  company: "",
  position: "",
  employment_type: "",
  start_date: "",
  end_date: "",
  description: "",
};

function Profile() {
  const { user } = useAuth();

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const [phone, setPhone] = useState("");
  const [location, setLocation] = useState("");
  const [headline, setHeadline] = useState("");
  const [summary, setSummary] = useState("");
  const [skillsInput, setSkillsInput] = useState("");
  const [education, setEducation] = useState([]);
  const [experience, setExperience] = useState([]);
  const [experienceYears, setExperienceYears] = useState("");
  const [links, setLinks] = useState({
    linkedIn: "",
    github: "",
    portfolio: "",
  });

  useEffect(() => {
    fetchProfile();
  }, []);

  async function fetchProfile() {
    setLoading(true);
    setError("");
    try {
      const response = await api.get("/profile/me");
      const data = response.data;
      setPhone(data.phone || "");
      setLocation(data.location || "");
      setHeadline(data.headline || "");
      setSummary(data.summary || "");
      setSkillsInput((data.skills || []).join(", "));
      setEducation(data.education || []);
      setExperience(data.experience || []);
      setExperienceYears(data.experience_years ?? "");
      setLinks({
        linkedIn: data.links?.linkedIn || "",
        github: data.links?.github || "",
        portfolio: data.links?.portfolio || "",
      });
    } catch (err) {
      if (err.response?.status === 404) {
        // First-time candidate has no saved profile yet.
        setError("");
      } else {
        setError(
          err.response?.data?.detail || "Unable to load candidate profile."
        );
      }
    } finally {
      setLoading(false);
    }
  }

  async function handleSave(event) {
    event.preventDefault();
    setSaving(true);
    setError("");
    setMessage("");

    const skills = skillsInput
      .split(",")
      .map((item) => item.trim())
      .filter(Boolean);

    const cleanedEducation = education
      .filter((item) => item.degree.trim() && item.institution.trim())
      .map((item) => ({
        degree: item.degree.trim(),
        institution: item.institution.trim(),
        field_of_study: item.field_of_study?.trim() || null,
        start_year: item.start_year?.trim() || null,
        end_year: item.end_year?.trim() || null,
        grade: item.grade?.trim() || null,
        graduation_year: item.graduation_year == null || item.graduation_year === "" ? null : Number(item.graduation_year),
        cgpa: item.cgpa == null || item.cgpa === "" ? null : Number(item.cgpa),
      }));

    const cleanedExperience = experience
      .filter((item) => item.company.trim() && item.position.trim())
      .map((item) => ({
        company: item.company.trim(),
        position: item.position.trim(),
        employment_type: item.employment_type?.trim() || null,
        start_date: item.start_date?.trim() || null,
        end_date: item.end_date?.trim() || null,
        description: item.description?.trim() || null,
      }));

    const payload = {
      phone: phone.trim() || null,
      location: location.trim() || null,
      headline: headline.trim() || null,
      summary: summary.trim() || null,
      skills,
      education: cleanedEducation,
      experience: cleanedExperience,
      experience_years: experienceYears === "" ? null : Number(experienceYears),
      links: {
        linkedIn: links.linkedIn.trim() || null,
        github: links.github.trim() || null,
        portfolio: links.portfolio.trim() || null,
      },
    };

    try {
      await api.put("/profile/me", payload);
      setMessage("Candidate profile saved successfully!");
      await fetchProfile();
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to save candidate profile."
      );
    } finally {
      setSaving(false);
    }
  }

  function updateEducationField(index, field, value) {
    setEducation((prev) =>
      prev.map((item, idx) =>
        idx === index ? { ...item, [field]: value, ...(field === "graduation_year" ? { end_year: value } : {}) } : item
      )
    );
  }

  function updateExperienceField(index, field, value) {
    setExperience((prev) =>
      prev.map((item, idx) =>
        idx === index ? { ...item, [field]: value } : item
      )
    );
  }

  return (
    <div className="cp-page">
      <section className="cp-header">
        <div>
          <p className="eyebrow">CANDIDATE PROFILE</p>
          <h1>{user?.name || "Candidate"}&apos;s Profile</h1>
          <p>
            Maintain your career details, skills, education, and links so
            CareerPilot can personalize skill gap analysis and job
            recommendations.
          </p>
        </div>

        <button
          type="button"
          className="refresh-button"
          onClick={fetchProfile}
          disabled={loading}
        >
          {loading ? "Loading..." : "↻ Refresh"}
        </button>
      </section>

      {error && <div className="resume-alert resume-alert-error">{error}</div>}
      {message && (
        <div className="resume-alert resume-alert-success">{message}</div>
      )}

      {loading ? (
        <div className="cp-card">Loading profile...</div>
      ) : (
        <form className="cp-form" onSubmit={handleSave}>
          <section className="cp-card">
            <h2>Basic Details</h2>
            <div className="cp-form-grid">
              <div className="cp-field">
                <label htmlFor="profile-headline">Target Headline</label>
                <input
                  id="profile-headline"
                  value={headline}
                  onChange={(e) => setHeadline(e.target.value)}
                  placeholder="e.g. B.Tech CSE Final Year · Backend Developer"
                  maxLength={200}
                />
              </div>

              <div className="cp-field">
                <label htmlFor="profile-location">Preferred Location</label>
                <input
                  id="profile-location"
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                  placeholder="e.g. Hyderabad, Bengaluru, Remote"
                  maxLength={150}
                />
              </div>

              <div className="cp-field">
                <label htmlFor="profile-phone">Phone Number</label>
                <input
                  id="profile-phone"
                  value={phone}
                  onChange={(e) => setPhone(e.target.value)}
                  placeholder="+91 9876543210"
                  maxLength={200}
                />
              </div>

              <div className="cp-field">
                <label htmlFor="profile-skills">
                  Technical Skills (comma-separated)
                </label>
                <input
                  id="profile-skills"
                  value={skillsInput}
                  onChange={(e) => setSkillsInput(e.target.value)}
                  placeholder="Java, Python, React, SQL, FastAPI"
                />
              </div>
            </div>

            <div className="cp-field" style={{ marginTop: 14 }}>
              <label htmlFor="profile-summary">Career Summary</label>
              <textarea
                id="profile-summary"
                rows={4}
                value={summary}
                onChange={(e) => setSummary(e.target.value)}
                placeholder="Briefly describe your strengths, projects, and career goals..."
                maxLength={2000}
              />
            </div>
          </section>

          <section className="cp-card">
            <div className="cp-row-between">
              <h2>Education</h2>
              <button
                type="button"
                className="cp-secondary-btn"
                onClick={() =>
                  setEducation((prev) => [...prev, { ...emptyEducation }])
                }
              >
                + Add Education
              </button>
            </div>

            {education.length === 0 ? (
              <p className="cp-muted">No education entries added yet.</p>
            ) : (
              education.map((edu, index) => (
                <div className="cp-subbox" key={index}>
                  <div className="cp-form-grid">
                    <div className="cp-field">
                      <label>Degree</label>
                      <input
                        value={edu.degree}
                        onChange={(e) =>
                          updateEducationField(index, "degree", e.target.value)
                        }
                        placeholder="B.Tech"
                        required
                      />
                    </div>
                    <div className="cp-field">
                      <label>Institution</label>
                      <input
                        value={edu.institution}
                        onChange={(e) =>
                          updateEducationField(
                            index,
                            "institution",
                            e.target.value
                          )
                        }
                        placeholder="University / College Name"
                        required
                      />
                    </div>
                    <div className="cp-field">
                      <label>Field of Study</label>
                      <input
                        value={edu.field_of_study || ""}
                        onChange={(e) =>
                          updateEducationField(
                            index,
                            "field_of_study",
                            e.target.value
                          )
                        }
                        placeholder="Computer Science & Engineering"
                      />
                    </div>
                    <div className="cp-field">
                      <label>Other grade or percentage (optional)</label>
                      <input
                        value={edu.grade || ""}
                        onChange={(e) =>
                          updateEducationField(index, "grade", e.target.value)
                        }
                        placeholder="e.g. 85% or First Class"
                      />
                    </div>
                    <div className="cp-field">
                      <label>Graduation year (expected or completed)</label>
                      <input type="number" min={1900} max={2100} step={1}
                        value={edu.graduation_year ?? (/^\d{4}$/.test(edu.end_year || "") ? edu.end_year : "")}
                        onChange={(e) => updateEducationField(index, "graduation_year", e.target.value)}
                        placeholder="2027" />
                    </div>
                    <div className="cp-field">
                      <label>CGPA out of 10 (optional)</label>
                      <input type="number" min={0} max={10} step={0.01}
                        value={edu.cgpa ?? ""}
                        onChange={(e) => updateEducationField(index, "cgpa", e.target.value)}
                        placeholder="8.2" />
                    </div>
                  </div>
                  <div style={{ marginTop: 10 }}>
                    <button
                      type="button"
                      className="cp-danger-btn"
                      onClick={() =>
                        setEducation((prev) =>
                          prev.filter((_, idx) => idx !== index)
                        )
                      }
                    >
                      Remove
                    </button>
                  </div>
                </div>
              ))
            )}
          </section>

          <section className="cp-card">
            <div className="cp-field" style={{ marginBottom: 16 }}>
              <label htmlFor="experience-years">Total relevant professional experience (years, optional)</label>
              <input id="experience-years" type="number" min={0} max={60} step={0.1}
                value={experienceYears} onChange={(e) => setExperienceYears(e.target.value)}
                placeholder="0 for fresher" />
              <p className="cp-muted">Leave blank if not provided; experience is never estimated from the number of entries.</p>
            </div>
            <div className="cp-row-between">
              <h2>Experience &amp; Internships</h2>
              <button
                type="button"
                className="cp-secondary-btn"
                onClick={() =>
                  setExperience((prev) => [...prev, { ...emptyExperience }])
                }
              >
                + Add Experience
              </button>
            </div>

            {experience.length === 0 ? (
              <p className="cp-muted">No experience entries added yet.</p>
            ) : (
              experience.map((exp, index) => (
                <div className="cp-subbox" key={index}>
                  <div className="cp-form-grid">
                    <div className="cp-field">
                      <label>Company</label>
                      <input
                        value={exp.company}
                        onChange={(e) =>
                          updateExperienceField(index, "company", e.target.value)
                        }
                        placeholder="Company Name"
                        required
                      />
                    </div>
                    <div className="cp-field">
                      <label>Position</label>
                      <input
                        value={exp.position}
                        onChange={(e) =>
                          updateExperienceField(
                            index,
                            "position",
                            e.target.value
                          )
                        }
                        placeholder="Software Engineer Intern"
                        required
                      />
                    </div>
                    <div className="cp-field">
                      <label>Start Date</label>
                      <input
                        value={exp.start_date || ""}
                        onChange={(e) =>
                          updateExperienceField(
                            index,
                            "start_date",
                            e.target.value
                          )
                        }
                        placeholder="May 2025"
                      />
                    </div>
                    <div className="cp-field">
                      <label>End Date</label>
                      <input
                        value={exp.end_date || ""}
                        onChange={(e) =>
                          updateExperienceField(
                            index,
                            "end_date",
                            e.target.value
                          )
                        }
                        placeholder="Jul 2025 or Present"
                      />
                    </div>
                  </div>
                  <div className="cp-field" style={{ marginTop: 10 }}>
                    <label>Description</label>
                    <textarea
                      rows={2}
                      value={exp.description || ""}
                      onChange={(e) =>
                        updateExperienceField(
                          index,
                          "description",
                          e.target.value
                        )
                      }
                      placeholder="Key responsibilities and achievements"
                    />
                  </div>
                  <div style={{ marginTop: 10 }}>
                    <button
                      type="button"
                      className="cp-danger-btn"
                      onClick={() =>
                        setExperience((prev) =>
                          prev.filter((_, idx) => idx !== index)
                        )
                      }
                    >
                      Remove
                    </button>
                  </div>
                </div>
              ))
            )}
          </section>

          <section className="cp-card">
            <h2>Portfolio &amp; Social Links</h2>
            <div className="cp-grid-3">
              <div className="cp-field">
                <label htmlFor="link-linkedin">LinkedIn URL</label>
                <input
                  id="link-linkedin"
                  value={links.linkedIn}
                  onChange={(e) =>
                    setLinks((prev) => ({ ...prev, linkedIn: e.target.value }))
                  }
                  placeholder="https://linkedin.com/in/..."
                />
              </div>

              <div className="cp-field">
                <label htmlFor="link-github">GitHub URL</label>
                <input
                  id="link-github"
                  value={links.github}
                  onChange={(e) =>
                    setLinks((prev) => ({ ...prev, github: e.target.value }))
                  }
                  placeholder="https://github.com/..."
                />
              </div>

              <div className="cp-field">
                <label htmlFor="link-portfolio">Portfolio URL</label>
                <input
                  id="link-portfolio"
                  value={links.portfolio}
                  onChange={(e) =>
                    setLinks((prev) => ({ ...prev, portfolio: e.target.value }))
                  }
                  placeholder="https://your-portfolio.dev"
                />
              </div>
            </div>
          </section>

          <div>
            <button type="submit" className="primary-button" disabled={saving}>
              {saving ? "Saving Profile..." : "Save Profile"}
            </button>
          </div>
        </form>
      )}
    </div>
  );
}

export default Profile;
