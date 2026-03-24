import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { Search, MapPin, DollarSign, Clock, Building, CheckCircle, AlertTriangle, Filter, X } from 'lucide-react'
import './InternshipList.css'

// Mock internship data - will be replaced with API call later
const mockInternships = [
  {
    id: '1',
    title: 'Software Development Intern',
    company: 'TechCorp Solutions',
    location: 'Remote',
    type: 'Remote',
    compensation: 'Paid',
    stipend: '₹15,000 - ₹25,000/month',
    duration: '3-6 months',
    required_skills: ['Python', 'JavaScript', 'React', 'Git'],
    preferred_skills: ['Node.js', 'MongoDB', 'AWS'],
    description: 'Join our dynamic team to work on cutting-edge web applications. You will collaborate with experienced developers and contribute to real-world projects.',
    responsibilities: [
      'Develop and maintain web applications',
      'Write clean, maintainable code',
      'Participate in code reviews',
      'Collaborate with cross-functional teams'
    ],
    trust_score: 95,
    verification_status: 'Verified',
    posted_date: '2026-02-05',
    deadline: '2026-03-15',
    match_percentage: 85
  },
  {
    id: '2',
    title: 'Data Science Intern',
    company: 'DataMinds Analytics',
    location: 'Bangalore, India',
    type: 'Hybrid',
    compensation: 'Paid',
    stipend: '₹20,000 - ₹30,000/month',
    duration: '6 months',
    required_skills: ['Python', 'Machine Learning', 'SQL', 'Data Analysis'],
    preferred_skills: ['TensorFlow', 'PyTorch', 'Tableau'],
    description: 'Work with our data science team to build predictive models and analyze large datasets. Gain hands-on experience with real-world data problems.',
    responsibilities: [
      'Build and train machine learning models',
      'Analyze and visualize data',
      'Create data pipelines',
      'Present findings to stakeholders'
    ],
    trust_score: 92,
    verification_status: 'Verified',
    posted_date: '2026-02-08',
    deadline: '2026-03-20',
    match_percentage: 78
  },
  {
    id: '3',
    title: 'Frontend Developer Intern',
    company: 'WebWorks Studio',
    location: 'Mumbai, India',
    type: 'On-site',
    compensation: 'Paid',
    stipend: '₹12,000 - ₹18,000/month',
    duration: '3 months',
    required_skills: ['HTML', 'CSS', 'JavaScript', 'React'],
    preferred_skills: ['TypeScript', 'Redux', 'Tailwind CSS'],
    description: 'Create beautiful and responsive user interfaces for our clients. Learn modern frontend development practices and tools.',
    responsibilities: [
      'Build responsive web interfaces',
      'Implement designs from Figma',
      'Optimize web performance',
      'Ensure cross-browser compatibility'
    ],
    trust_score: 88,
    verification_status: 'Verified',
    posted_date: '2026-02-07',
    deadline: '2026-03-10',
    match_percentage: 92
  },
  {
    id: '4',
    title: 'Mobile App Development Intern',
    company: 'AppVentures',
    location: 'Remote',
    type: 'Remote',
    compensation: 'Paid',
    stipend: '₹18,000 - ₹28,000/month',
    duration: '4-6 months',
    required_skills: ['React Native', 'JavaScript', 'Mobile Development'],
    preferred_skills: ['Flutter', 'Firebase', 'REST API'],
    description: 'Develop cross-platform mobile applications using React Native. Work on features used by thousands of users.',
    responsibilities: [
      'Develop mobile app features',
      'Integrate APIs and services',
      'Test and debug applications',
      'Collaborate with designers'
    ],
    trust_score: 90,
    verification_status: 'Verified',
    posted_date: '2026-02-06',
    deadline: '2026-03-18',
    match_percentage: 70
  },
  {
    id: '5',
    title: 'DevOps Intern',
    company: 'CloudOps Inc',
    location: 'Pune, India',
    type: 'Hybrid',
    compensation: 'Paid',
    stipend: '₹22,000 - ₹32,000/month',
    duration: '6 months',
    required_skills: ['Linux', 'Docker', 'Git', 'CI/CD'],
    preferred_skills: ['Kubernetes', 'AWS', 'Terraform', 'Jenkins'],
    description: 'Learn cloud infrastructure and automation. Help maintain and improve our deployment pipelines.',
    responsibilities: [
      'Manage cloud infrastructure',
      'Automate deployment processes',
      'Monitor system performance',
      'Troubleshoot production issues'
    ],
    trust_score: 94,
    verification_status: 'Verified',
    posted_date: '2026-02-04',
    deadline: '2026-03-12',
    match_percentage: 65
  },
  {
    id: '6',
    title: 'UI/UX Design Intern',
    company: 'DesignHub',
    location: 'Remote',
    type: 'Remote',
    compensation: 'Paid',
    stipend: '₹10,000 - ₹15,000/month',
    duration: '3 months',
    required_skills: ['Figma', 'UI Design', 'UX Research'],
    preferred_skills: ['Adobe XD', 'Prototyping', 'User Testing'],
    description: 'Create intuitive and beautiful user experiences. Work on real client projects and build your portfolio.',
    responsibilities: [
      'Design user interfaces',
      'Conduct user research',
      'Create prototypes',
      'Collaborate with developers'
    ],
    trust_score: 86,
    verification_status: 'Use Caution',
    posted_date: '2026-02-09',
    deadline: '2026-03-25',
    match_percentage: 55
  }
]

function InternshipList() {
  const navigate = useNavigate()
  const [internships, setInternships] = useState([])
  const [filteredInternships, setFilteredInternships] = useState([])
  const [loading, setLoading] = useState(true)
  const [searchQuery, setSearchQuery] = useState('')
  const [showFilters, setShowFilters] = useState(false)
  
  // Filter states
  const [filters, setFilters] = useState({
    type: 'All',
    compensation: 'All',
    minMatch: 0
  })

  useEffect(() => {
    loadInternships()
  }, [])

  useEffect(() => {
    applyFilters()
  }, [searchQuery, filters, internships])

  const loadInternships = async () => {
    try {
      setLoading(true)
      // TODO: Replace with actual API call
      // const response = await internshipAPI.search.search({})
      
      // Simulate API delay
      await new Promise(resolve => setTimeout(resolve, 500))
      
      setInternships(mockInternships)
      setFilteredInternships(mockInternships)
    } catch (error) {
      console.error('Error loading internships:', error)
    } finally {
      setLoading(false)
    }
  }

  const applyFilters = () => {
    let filtered = [...internships]

    // Search filter
    if (searchQuery) {
      const query = searchQuery.toLowerCase()
      filtered = filtered.filter(internship =>
        internship.title.toLowerCase().includes(query) ||
        internship.company.toLowerCase().includes(query) ||
        internship.location.toLowerCase().includes(query) ||
        internship.required_skills.some(skill => skill.toLowerCase().includes(query))
      )
    }

    // Type filter
    if (filters.type !== 'All') {
      filtered = filtered.filter(internship => internship.type === filters.type)
    }

    // Compensation filter
    if (filters.compensation !== 'All') {
      filtered = filtered.filter(internship => internship.compensation === filters.compensation)
    }

    // Match percentage filter
    if (filters.minMatch > 0) {
      filtered = filtered.filter(internship => internship.match_percentage >= filters.minMatch)
    }

    // Sort by match percentage (highest first)
    filtered.sort((a, b) => b.match_percentage - a.match_percentage)

    setFilteredInternships(filtered)
  }

  const getVerificationBadge = (status, trustScore) => {
    if (status === 'Verified' && trustScore >= 80) {
      return (
        <span className="verification-badge verified">
          <CheckCircle size={14} />
          Verified
        </span>
      )
    } else if (status === 'Use Caution' || trustScore < 80) {
      return (
        <span className="verification-badge caution">
          <AlertTriangle size={14} />
          Use Caution
        </span>
      )
    }
    return null
  }

  const getMatchColor = (percentage) => {
    if (percentage >= 80) return 'var(--green-primary)'
    if (percentage >= 60) return 'var(--orange-primary)'
    return 'var(--text-light)'
  }

  if (loading) {
    return (
      <div className="internship-list-container">
        <div className="loading-state">
          <div className="spinner"></div>
          <p>Loading internships...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="internship-list-container">
      {/* Header */}
      <div className="internship-header">
        <div>
          <h1>Internship Opportunities</h1>
          <p className="subtitle">
            {filteredInternships.length} internships match your profile
          </p>
        </div>
        <button 
          className="btn btn-primary"
          onClick={() => navigate('/internship-profile')}
        >
          Edit Profile
        </button>
      </div>

      {/* Search and Filters */}
      <div className="search-filter-section">
        <div className="search-box">
          <Search size={20} />
          <input
            type="text"
            placeholder="Search by title, company, location, or skills..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
          />
          {searchQuery && (
            <button className="clear-search" onClick={() => setSearchQuery('')}>
              <X size={16} />
            </button>
          )}
        </div>

        <button 
          className="filter-toggle-btn"
          onClick={() => setShowFilters(!showFilters)}
        >
          <Filter size={18} />
          Filters
          {(filters.type !== 'All' || filters.compensation !== 'All' || filters.minMatch > 0) && (
            <span className="filter-active-dot"></span>
          )}
        </button>
      </div>

      {/* Filter Panel */}
      {showFilters && (
        <div className="filter-panel">
          <div className="filter-group">
            <label>Internship Type</label>
            <select
              value={filters.type}
              onChange={(e) => setFilters({ ...filters, type: e.target.value })}
            >
              <option value="All">All Types</option>
              <option value="Remote">Remote</option>
              <option value="On-site">On-site</option>
              <option value="Hybrid">Hybrid</option>
            </select>
          </div>

          <div className="filter-group">
            <label>Compensation</label>
            <select
              value={filters.compensation}
              onChange={(e) => setFilters({ ...filters, compensation: e.target.value })}
            >
              <option value="All">All</option>
              <option value="Paid">Paid Only</option>
              <option value="Unpaid">Unpaid</option>
            </select>
          </div>

          <div className="filter-group">
            <label>Minimum Match: {filters.minMatch}%</label>
            <input
              type="range"
              min="0"
              max="100"
              step="10"
              value={filters.minMatch}
              onChange={(e) => setFilters({ ...filters, minMatch: parseInt(e.target.value) })}
            />
          </div>

          <button
            className="clear-filters-btn"
            onClick={() => setFilters({ type: 'All', compensation: 'All', minMatch: 0 })}
          >
            Clear Filters
          </button>
        </div>
      )}

      {/* Internship List */}
      <div className="internship-grid">
        {filteredInternships.length === 0 ? (
          <div className="empty-state">
            <div className="empty-state-icon">🔍</div>
            <h3>No internships found</h3>
            <p>Try adjusting your search or filters</p>
          </div>
        ) : (
          filteredInternships.map((internship) => (
            <div key={internship.id} className="internship-card">
              {/* Header */}
              <div className="internship-card-header">
                <div>
                  <h3 className="internship-title">{internship.title}</h3>
                  <p className="internship-company">
                    <Building size={16} />
                    {internship.company}
                  </p>
                </div>
                {getVerificationBadge(internship.verification_status, internship.trust_score)}
              </div>

              {/* Match Percentage */}
              <div className="match-indicator">
                <div className="match-bar">
                  <div 
                    className="match-fill"
                    style={{ 
                      width: `${internship.match_percentage}%`,
                      background: getMatchColor(internship.match_percentage)
                    }}
                  ></div>
                </div>
                <span className="match-text" style={{ color: getMatchColor(internship.match_percentage) }}>
                  {internship.match_percentage}% Match
                </span>
              </div>

              {/* Details */}
              <div className="internship-details">
                <div className="detail-item">
                  <MapPin size={16} />
                  <span>{internship.location}</span>
                </div>
                <div className="detail-item">
                  <DollarSign size={16} />
                  <span>{internship.stipend}</span>
                </div>
                <div className="detail-item">
                  <Clock size={16} />
                  <span>{internship.duration}</span>
                </div>
              </div>

              {/* Skills */}
              <div className="skills-section">
                <p className="skills-label">Required Skills:</p>
                <div className="skills-tags">
                  {internship.required_skills.slice(0, 4).map((skill, idx) => (
                    <span key={idx} className="skill-tag">{skill}</span>
                  ))}
                  {internship.required_skills.length > 4 && (
                    <span className="skill-tag more">+{internship.required_skills.length - 4} more</span>
                  )}
                </div>
              </div>

              {/* Description */}
              <p className="internship-description">
                {internship.description.substring(0, 120)}...
              </p>

              {/* Footer */}
              <div className="internship-card-footer">
                <span className="deadline-text">
                  Deadline: {new Date(internship.deadline).toLocaleDateString('en-IN', { day: 'numeric', month: 'short' })}
                </span>
                <button 
                  className="view-details-btn"
                  onClick={() => navigate(`/internship/${internship.id}`)}
                >
                  View Details →
                </button>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  )
}

export default InternshipList
