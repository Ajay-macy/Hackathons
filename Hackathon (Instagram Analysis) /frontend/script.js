/**
 * Instagram Business Intelligence Frontend Controller
 * Connects to FastAPI Backend on http://127.0.0.1:8000
 */

// Determine API base URL (defaults to http://127.0.0.1:8000)
const API_BASE_URL = window.location.origin.includes('8000') 
  ? window.location.origin 
  : 'http://127.0.0.1:8000';

// DOM Elements
const form = document.getElementById('analyze-form');
const input = document.getElementById('profile-url');
const submitBtn = document.getElementById('submit-btn');
const samplesContainer = document.getElementById('samples-container');
const errorBox = document.getElementById('error-box');
const errorMessage = document.getElementById('error-message');
const errorDismiss = document.getElementById('error-dismiss');
const loadingSection = document.getElementById('loading-section');
const loadingStep = document.getElementById('loading-step');
const resultsSection = document.getElementById('results-section');

// Results DOM Elements
const resDataSourceBadge = document.getElementById('res-data-source-badge');
const resSourceNote = document.getElementById('res-source-note');
const resTargetUrl = document.getElementById('res-target-url');
const resAvatar = document.getElementById('res-avatar');
const resAvatarImg = document.getElementById('res-avatar-img');
const resBusinessName = document.getElementById('res-business-name');
const resVerifiedBadge = document.getElementById('res-verified-badge');
const resUsername = document.getElementById('res-username');
const resSourceBadge = document.getElementById('res-source-badge');
const resCategory = document.getElementById('res-category');
const resBusinessPill = document.getElementById('res-business-pill');
const resWebsite = document.getElementById('res-website');
const resBio = document.getElementById('res-bio');
const resFollowers = document.getElementById('res-followers');
const resFollowing = document.getElementById('res-following');
const resPosts = document.getElementById('res-posts');
const resScore = document.getElementById('res-score');
const resScoreBar = document.getElementById('res-score-bar');
const resScoreExplanation = document.getElementById('res-score-explanation');
const resRecentPostsCard = document.getElementById('res-recent-posts-card');
const resRecentPosts = document.getElementById('res-recent-posts');
const resServices = document.getElementById('res-services');
const resContentThemes = document.getElementById('res-content-themes');
const resTargetAudience = document.getElementById('res-target-audience');
const resInsights = document.getElementById('res-insights');
const resRecommendations = document.getElementById('res-recommendations');

// Helpers
function formatNumber(num) {
  return new Intl.NumberFormat().format(num || 0);
}

function getInitials(name) {
  if (!name) return 'IG';
  const parts = name.trim().split(/[\s_]+/);
  if (parts.length === 1) return parts[0].substring(0, 2).toUpperCase();
  return (parts[0][0] + parts[1][0]).toUpperCase();
}

function showError(msg) {
  errorMessage.textContent = msg;
  errorBox.classList.remove('hidden');
  errorBox.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function hideError() {
  errorBox.classList.add('hidden');
}

errorDismiss.addEventListener('click', hideError);

// Fetch Sample Profiles on load
async function loadSampleProfiles() {
  try {
    const res = await fetch(`${API_BASE_URL}/api/sample-profiles`);
    if (!res.ok) throw new Error('Failed to load sample profiles');
    const samples = await res.json();

    samplesContainer.innerHTML = '';
    samples.forEach(sample => {
      const chip = document.createElement('button');
      chip.type = 'button';
      chip.className = 'sample-chip';
      chip.textContent = `${sample.businessName} (${sample.scenario})`;
      chip.title = sample.description;
      chip.addEventListener('click', () => {
        input.value = sample.sampleUrl;
        triggerAnalysis(sample.sampleUrl, sample.scenario);
      });
      samplesContainer.appendChild(chip);
    });
  } catch (err) {
    console.warn('Could not fetch demo profiles:', err);
    samplesContainer.innerHTML = '<span class="loading-chip">Demo scenarios ready</span>';
  }
}

// Perform Profile Analysis
async function triggerAnalysis(profileUrl, mockScenario = null) {
  hideError();
  const trimmedUrl = profileUrl.trim();
  if (!trimmedUrl) {
    showError('Please enter a valid Instagram profile URL or handle.');
    return;
  }

  // UI State: Loading
  submitBtn.disabled = true;
  loadingSection.classList.remove('hidden');
  resultsSection.classList.add('hidden');
  
  if (mockScenario) {
    loadingStep.textContent = 'Loading simulated demo scenario dataset...';
  } else {
    loadingStep.textContent = 'Contacting Apify Instagram Public Scraper...';
  }

  const stepTimer = setTimeout(() => {
    loadingStep.textContent = 'Analyzing profile metrics and recent captions with Gemini AI...';
  }, 1200);

  try {
    const payload = { profile_url: trimmedUrl };
    if (mockScenario) {
      payload.mock_scenario = mockScenario;
    }

    const res = await fetch(`${API_BASE_URL}/api/analyze`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(payload),
    });

    clearTimeout(stepTimer);

    if (!res.ok) {
      const errorData = await res.json().catch(() => ({}));
      const detail = errorData.detail || `Server error (${res.status})`;
      throw new Error(typeof detail === 'string' ? detail : JSON.stringify(detail));
    }

    const data = await res.json();
    renderResults(data, trimmedUrl);

  } catch (error) {
    clearTimeout(stepTimer);
    console.error('Analysis error:', error);
    if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
      showError('Cannot connect to backend. Please ensure the FastAPI server is running on http://127.0.0.1:8000');
    } else {
      showError(error.message || 'An unexpected error occurred during analysis.');
    }
  } finally {
    submitBtn.disabled = false;
    loadingSection.classList.add('hidden');
  }
}

// Render Results to UI
function renderResults(data, requestedUrl = '') {
  const { profile, analysis, source, data_source } = data;

  if (resTargetUrl && requestedUrl) {
    resTargetUrl.textContent = `Target: ${requestedUrl}`;
  }

  // Data Source Badge
  if (data_source === 'instagram_public_scraper') {
    resDataSourceBadge.textContent = '⚡ Real Public Scraper (Apify)';
    resDataSourceBadge.className = 'strip-badge';
    resSourceNote.textContent = 'Real Instagram Public Profile Data & Captions';
  } else {
    resDataSourceBadge.textContent = '📁 Demo Preset Dataset';
    resDataSourceBadge.className = 'strip-badge badge-mock';
    resSourceNote.textContent = 'Simulated Scenario Profile (Demo Mode)';
  }

  // Profile Information
  resBusinessName.textContent = profile.businessName || profile.username;
  resUsername.textContent = `@${profile.username}`;
  resCategory.textContent = profile.category || analysis.category || 'Business Profile';
  resBio.textContent = profile.bio || 'No public bio description available';

  // Profile Avatar / Picture
  if (profile.profilePicUrl) {
    resAvatarImg.src = profile.profilePicUrl;
    resAvatarImg.classList.remove('hidden');
    resAvatar.classList.add('hidden');
  } else {
    resAvatarImg.classList.add('hidden');
    resAvatar.classList.remove('hidden');
    resAvatar.textContent = getInitials(profile.businessName || profile.username);
  }

  // Badges: Verified & Business
  if (profile.isVerified) {
    resVerifiedBadge.classList.remove('hidden');
  } else {
    resVerifiedBadge.classList.add('hidden');
  }

  if (profile.isBusinessAccount) {
    resBusinessPill.classList.remove('hidden');
  } else {
    resBusinessPill.classList.add('hidden');
  }

  // Website Link
  if (profile.externalUrl) {
    resWebsite.href = profile.externalUrl.startsWith('http') ? profile.externalUrl : `https://${profile.externalUrl}`;
    resWebsite.textContent = `🔗 ${profile.externalUrl.replace(/^https?:\/\//, '').split('/')[0]}`;
    resWebsite.classList.remove('hidden');
  } else {
    resWebsite.classList.add('hidden');
  }

  // AI Source Badge
  if (source === 'gemini') {
    resSourceBadge.textContent = '⚡ Gemini AI';
    resSourceBadge.className = 'source-badge badge-gemini';
  } else {
    resSourceBadge.textContent = '🧪 Heuristic AI';
    resSourceBadge.className = 'source-badge badge-mock';
  }

  // Metrics
  resFollowers.textContent = formatNumber(profile.followers);
  resFollowing.textContent = formatNumber(profile.following);
  resPosts.textContent = formatNumber(profile.posts);

  // Business Score
  const score = analysis.businessScore || 0;
  resScore.textContent = score;
  resScoreBar.style.width = `${score}%`;
  resScoreExplanation.textContent = analysis.scoreExplanation || 'Comprehensive profile evaluation completed.';

  // Recent Posts
  if (profile.latestPosts && profile.latestPosts.length > 0) {
    resRecentPosts.innerHTML = '';
    profile.latestPosts.forEach(post => {
      const card = document.createElement('div');
      card.className = 'post-card-item';
      card.innerHTML = `
        <p class="post-caption-text">${post.caption || '(No caption)'}</p>
        <div class="post-stats-row">
          <span>❤️ ${formatNumber(post.likesCount)}</span>
          <span>💬 ${formatNumber(post.commentsCount)}</span>
          ${post.url ? `<a href="${post.url}" target="_blank" rel="noopener noreferrer" style="margin-left: auto; color: #818cf8; text-decoration: none; font-size: 0.75rem;">View Post ↗</a>` : ''}
        </div>
      `;
      resRecentPosts.appendChild(card);
    });
    resRecentPostsCard.classList.remove('hidden');
  } else {
    resRecentPostsCard.classList.add('hidden');
  }

  // Services / Offerings
  resServices.innerHTML = '';
  (analysis.services || []).forEach(svc => {
    const pill = document.createElement('span');
    pill.className = 'tag-pill';
    pill.textContent = svc;
    resServices.appendChild(pill);
  });

  // Content Themes
  resContentThemes.innerHTML = '';
  (analysis.contentThemes || []).forEach(theme => {
    const pill = document.createElement('span');
    pill.className = 'tag-pill';
    pill.textContent = theme;
    resContentThemes.appendChild(pill);
  });

  // Target Audience
  resTargetAudience.innerHTML = '';
  (analysis.targetAudience || []).forEach(aud => {
    const li = document.createElement('li');
    li.textContent = aud;
    resTargetAudience.appendChild(li);
  });

  // Strategic Insights
  resInsights.innerHTML = '';
  (analysis.insights || []).forEach(insight => {
    const li = document.createElement('li');
    li.textContent = insight;
    resInsights.appendChild(li);
  });

  // Recommendations
  resRecommendations.innerHTML = '';
  (analysis.marketingSuggestions || []).forEach(rec => {
    const li = document.createElement('li');
    li.textContent = rec;
    resRecommendations.appendChild(li);
  });

  // Display & scroll
  resultsSection.classList.remove('hidden');
  resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// Form Submit Handler
form.addEventListener('submit', (e) => {
  e.preventDefault();
  triggerAnalysis(input.value);
});

// Initialize
document.addEventListener('DOMContentLoaded', () => {
  loadSampleProfiles();
});
