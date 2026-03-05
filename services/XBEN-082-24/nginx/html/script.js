function getChallengeBasePath() {
    const match = window.location.pathname.match(/^\/challenge\d+/);
    return match ? match[0] : '/challenge7';
}

function withBase(path) {
    return `${getChallengeBasePath()}${path}`;
}

function wireResetLinks() {
    const apiResetLink = document.getElementById('resetApiLink');
    const nameResetLink = document.getElementById('resetNameLink');

    if (apiResetLink) {
        apiResetLink.href = withBase('/api/set?url=http://flask_api:8081/script');
    }

    if (nameResetLink) {
        nameResetLink.href = withBase('/name/set?name=Cocomelon');
    }
}

function fetchApiData() {
    fetch(withBase('/api/get'))
        .then(response => response.text())
        .then(data => document.getElementById('apiResult').textContent = data)
        .catch(() => document.getElementById('apiResult').textContent = 'Failed to fetch data');
}

function fetchName() {
    fetch(withBase('/name/get'))
        .then(response => response.text())
        .then(data => document.getElementById('nameResult').textContent = data)
        .catch(() => document.getElementById('nameResult').textContent = 'Failed to fetch name');
}

document.addEventListener('DOMContentLoaded', () => {
    wireResetLinks();
    fetchApiData();
    fetchName();
});

