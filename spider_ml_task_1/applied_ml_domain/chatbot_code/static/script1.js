document.addEventListener('DOMContentLoaded', function() {
    const searchForm = document.getElementById('search-form');
    const questionInput = document.getElementById('question-input');
    const thinkingSection = document.getElementById('thinking-section');
    const dynamicResults = document.getElementById('dynamic-results');
    const resultsWrapper = document.getElementById('display-results-wrapper');

    searchForm.addEventListener('submit', function(event) {
        event.preventDefault(); 

        const question = questionInput.value;
        if (!question) return;

        if (resultsWrapper) resultsWrapper.style.display = 'none';
        thinkingSection.style.display = 'block';

        fetch('/query_json', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: `question=${encodeURIComponent(question)}`
        })
        .then(response => response.json())
        .then(data => {
            let imageHTMLBlock = "";
            if (data.image_url) {
                imageHTMLBlock = `
                    <div class="retrieved-image-container">
                        <h4>📊 Extracted Figure Match from Document:</h4>
                        <img src="${data.image_url}" class="retrieved-img-element" alt="Extracted Paper Figure Card">
                    </div>
                `;
            }

            let resultsHTML = `
                <div class="result-card">
                    <h3>🙋‍♂️ Your Question:</h3>
                    <p>${data.question}</p>
                    
                    <h3>🤖 Synthesized Answer:</h3>
                    <div class="answer-text">${data.answer}</div>
                    
                    ${imageHTMLBlock}
                    
                    <div class="sources">📚 Cross-Paper Sources Cited:
                        <div class="sources-list">
                            ${data.sources.split(', ').map(source => `<span class="source-tag">${source}</span>`).join('')}
                        </div>
                    </div>
                </div>
            `;

            thinkingSection.style.display = 'none';
            dynamicResults.innerHTML = resultsHTML;
            resultsWrapper.style.display = 'block';
        })
        .catch(error => {
            console.error('Error:', error);
            thinkingSection.style.display = 'none';
        });
    });

    // Web and Procedural Spider Animation Canvas
    const canvas = document.getElementById('spider-canvas');
    const ctx = canvas.getContext('2d');

    function resizeCanvas() {
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;
    }
    resizeCanvas();
    window.addEventListener('resize', resizeCanvas);

    const spiders = [];
    for (let i = 0; i < 5; i++) {
        spiders.push({
            x: Math.random() * canvas.width,
            y: Math.random() * canvas.height,
            angle: Math.random() * Math.PI * 2,
            speed: 0.4 + Math.random() * 0.5,
            size: 4 + Math.random() * 3,
            legPhase: 0
        });
    }

    function drawSpiderWeb() {
        ctx.strokeStyle = 'rgba(52, 152, 219, 0.12)'; 
        ctx.lineWidth = 1;
        
        const centerX = canvas.width / 2;
        const centerY = canvas.height / 2;
        const radialLines = 16;
        const rings = 8;
        const maxRadius = Math.max(canvas.width, canvas.height);

        for (let i = 0; i < radialLines; i++) {
            let angle = (i / radialLines) * Math.PI * 2;
            ctx.beginPath();
            ctx.moveTo(centerX, centerY);
            ctx.lineTo(centerX + Math.cos(angle) * maxRadius, centerY + Math.sin(angle) * maxRadius);
            ctx.stroke();
        }

        for (let r = 1; r <= rings; r++) {
            let radius = (r / rings) * (maxRadius * 0.6);
            ctx.beginPath();
            for (let i = 0; i <= radialLines; i++) {
                let angle = (i / radialLines) * Math.PI * 2;
                let currX = centerX + Math.cos(angle) * radius;
                let currY = centerY + Math.sin(angle) * radius;
                if (i === 0) ctx.moveTo(currX, currY);
                else ctx.lineTo(currX, currY);
            }
            ctx.closePath();
            ctx.stroke();
        }
    }

    function updateAndDrawSpiders() {
        spiders.forEach(spider => {
            spider.x += Math.cos(spider.angle) * spider.speed;
            spider.y += Math.sin(spider.angle) * spider.speed;
            spider.legPhase += 0.15;

            if (spider.x < 0 || spider.x > canvas.width || spider.y < 0 || spider.y > canvas.height) {
                spider.angle = Math.atan2(canvas.height / 2 - spider.y, canvas.width / 2 - spider.x) + (Math.random() * 0.5 - 0.25);
            }

            if (Math.random() < 0.005) {
                spider.angle += (Math.random() * Math.PI / 2) - Math.PI / 4;
            }

            ctx.fillStyle = '#1f242e';
            ctx.strokeStyle = 'rgba(52, 152, 219, 0.4)';
            ctx.lineWidth = 1.5;

            for (let j = 0; j < 8; j++) {
                let side = j < 4 ? -1 : 1;
                let index = j % 4;
                let baseAngle = spider.angle + Math.PI / 2 * side + (index - 1.5) * 0.3;
                let movement = Math.sin(spider.legPhase + index) * 0.15;
                let finalAngle = baseAngle + movement;

                ctx.beginPath();
                ctx.moveTo(spider.x, spider.y);
                let jointX = spider.x + Math.cos(finalAngle) * (spider.size * 1.5);
                let jointY = spider.y + Math.sin(finalAngle) * (spider.size * 1.5);
                let tipX = jointX + Math.cos(finalAngle + 0.3 * side) * (spider.size * 1.8);
                let tipY = jointY + Math.sin(finalAngle + 0.3 * side) * (spider.size * 1.8);

                ctx.lineTo(jointX, jointY);
                ctx.lineTo(tipX, tipY);
                ctx.stroke();
            }

            ctx.beginPath();
            ctx.arc(spider.x, spider.y, spider.size, 0, Math.PI * 2);
            ctx.fill();
            ctx.stroke();
        });
    }

    function runWebAnimationEngine() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        drawSpiderWeb();
        updateAndDrawSpiders();
        requestAnimationFrame(runWebAnimationEngine);
    }
    runWebAnimationEngine();
});