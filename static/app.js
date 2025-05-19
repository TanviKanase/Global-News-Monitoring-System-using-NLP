document.querySelector('.fetch-button').addEventListener('click', function () {
    
    fetch('/fetch_news')
        .then(response => response.json())
        .then(data => {
            const newsContainer = document.getElementById('news-container');
            newsContainer.style.display = 'grid';
            newsContainer.innerHTML = ''; 

            data.forEach(article => {
                // Override `publishedAt` with the current date
                article.publishedAt = new Date().toISOString();

                const newsCard = document.createElement('div');
                newsCard.classList.add('news-card');
                newsCard.innerHTML = `
                    <img src="${article.urlToImage || 'https://via.placeholder.com/300x180'}" alt="News Image" class="news-image">
                    <div class="news-content">
                        <div class="news-title">${article.title}</div>
                        <div class="news-description">${article.description || 'No description available.'}</div>
                        <div class="news-footer">
                            <a href="${article.url}" class="news-source" target="_blank">Read More</a>
                            <span class="news-time">${new Date(article.publishedAt).toLocaleString()}</span>
                        </div>
                        <div class="news-sentiment">Sentiment: ${article.analysis.sentiment.toFixed(2)}</div>
                    </div>
                `;
                newsContainer.appendChild(newsCard);
            });
        })
        .catch(error => {
            console.error('Error fetching general news:', error);
        });

    fetch('/fetch_critical_news')
        .then(response => response.json())
        .then(data => {
            const criticalNewsContainer = document.getElementById('critical-news-container');
            criticalNewsContainer.innerHTML = ''; // Clear existing critical news

            data.forEach(article => {
                const criticalItem = document.createElement('div');
                criticalItem.classList.add('critical-news-item');
                criticalItem.innerHTML = `
                    <a href="${article.url}" target="_blank">${article.title}</a>
                `;
                criticalNewsContainer.appendChild(criticalItem);
            });
        })
        .catch(error => {
            console.error('Error fetching critical news:', error);
        });
});
