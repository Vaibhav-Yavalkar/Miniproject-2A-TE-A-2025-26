const quizQuestions = [
    {
        q: "When you have free time, you are most likely to:",
        options: [
            "A) Read a book or write a story.",
            "B) Listen to music or play an instrument.",
            "C) Play sports or go for a run.",
            "D) Solve a puzzle or a brain-teaser."
        ]
    },
    {
        q: "You find it easiest to learn new things when you:",
        options: [
            "A) Read about them and take notes.",
            "B) Hear them explained in a lecture or discussion.",
            "C) Learn through hands-on activities.",
            "D) See visual diagrams and charts."
        ]
    },
    {
        q: "Which statement best describes you?",
        options: [
            "A) You often have a song stuck in your head.",
            "B) You are good at remembering faces and places.",
            "C) You enjoy debating or giving presentations.",
            "D) You are skilled at understanding and solving complex problems."
        ]
    },
    {
        q: "When listening to a new song, you are most likely to focus on:",
        options: [
            "A) The rhythm and melody.",
            "B) The lyrics and the story they tell.",
            "C) The emotions the song evokes in you.",
            "D) The structure and patterns within the music."
        ]
    },
    {
        q: "You would rather spend an afternoon:",
        options: [
            "A) Building something with your hands.",
            "B) Watching a documentary.",
            "C) Chatting with friends.",
            "D) Planning your schedule for the week."
        ]
    },
    {
        q: "You are often described as:",
        options: [
            "A) Coordinated and good with physical activities.",
            "B) A great storyteller.",
            "C) A logical thinker.",
            "D) A good listener and empathetic friend."
        ]
    },
    {
        q: "When faced with a major decision, you first:",
        options: [
            "A) Create a pro-con list and analyze the options logically.",
            "B) Talk it over with people you trust.",
            "C) Go with your gut feeling or intuition.",
            "D) Visualize the potential outcomes."
        ]
    },
    {
        q: "Which of these subjects do you enjoy the most?",
        options: [
            "A) Science and mathematics.",
            "B) History and literature.",
            "C) Art and drama.",
            "D) Physical education."
        ]
    },
    {
        q: "When you get a new piece of furniture that requires assembly, you:",
        options: [
            "A) Look at the diagrams first to understand how the parts fit together.",
            "B) Read the text instructions step-by-step.",
            "C) Just start putting pieces together and figure it out as you go.",
            "D) Ask someone else to do it for you."
        ]
    },
    {
        q: "You have a great sense of direction and can:",
        options: [
            "A) Easily navigate using a map or your memory of a place.",
            "B) Remember spoken directions very well.",
            "C) Prefer to follow a GPS turn-by-turn.",
            "D) Often get lost in new places."
        ]
    },
    {
        q: "At a party, you are most likely to be found:",
        options: [
            "A) Mingling and talking with many different people.",
            "B) Having a deep conversation with one or two people.",
            "C) Observing the crowd from a quiet corner.",
            "D) Helping the host with drinks or music."
        ]
    },
    {
        q: "Your friends come to you for advice because you:",
        options: [
            "A) Are good at understanding their feelings and perspectives.",
            "B) Give logical, well-reasoned solutions.",
            "C) Share your own experiences to help them.",
            "D) Can lighten the mood with a good joke."
        ]
    },
    {
        q: "Which statement best describes your understanding of yourself?",
        options: [
            "A) You have a clear understanding of your own strengths, weaknesses, and emotions.",
            "B) You are still figuring things out and learning about yourself.",
            "C) You rely on feedback from others to understand yourself better.",
            "D) You don't spend much time on self-reflection."
        ]
    },
    {
        q: "When setting goals, you are most successful when:",
        options: [
            "A) The goals are personally meaningful and align with your values.",
            "B) You have a clear, step-by-step plan to follow.",
            "C) You work with a team to achieve them.",
            "D) There is a tangible reward for achieving them."
        ]
    },
    {
        q: "You feel most at ease and energized when you:",
        options: [
            "A) Spend time outdoors, whether it's in a park, hiking, or gardening.",
            "B) Are in a bustling city environment.",
            "C) Are at home with a good book or movie.",
            "D) Are working on a challenging project."
        ]
    }
];

const careerMap = {
    A: "Scientist, Writer, Researcher, Teacher",
    B: "Musician, Historian, Counselor, Speaker",
    C: "Artist, Actor, Designer, Athlete",
    D: "Engineer, Analyst, Project Manager, Developer"
};

function renderQuiz() {
    const form = document.getElementById('quizForm');
    quizQuestions.forEach((q, idx) => {
        const div = document.createElement('div');
        div.className = 'question';
        div.innerHTML = `<h3>Q${idx+1}. ${q.q}</h3>`;
        const optionsDiv = document.createElement('div');
        optionsDiv.className = 'options';
        q.options.forEach((opt, oidx) => {
            const label = document.createElement('label');
            label.innerHTML = `<input type="radio" name="q${idx}" value="${String.fromCharCode(65+oidx)}"> ${opt}`;
            optionsDiv.appendChild(label);
        });
        div.appendChild(optionsDiv);
        form.appendChild(div);
    });
}

function getCareerSuggestion(answers) {
    // Count most frequent answer
    const freq = {A:0, B:0, C:0, D:0};
    answers.forEach(a => { if(freq[a] !== undefined) freq[a]++; });
    const max = Math.max(...Object.values(freq));
    const mainType = Object.keys(freq).find(k => freq[k] === max);
    return careerMap[mainType] || "Please answer all questions.";
}

document.addEventListener('DOMContentLoaded', () => {
    renderQuiz();
    document.getElementById('submitBtn').onclick = function() {
        const answers = [];
        for(let i=0; i<quizQuestions.length; i++) {
            const val = document.querySelector(`input[name='q${i}']:checked`);
            if(val) answers.push(val.value);
        }
        if(answers.length !== quizQuestions.length) {
            document.getElementById('result').style.display = 'block';
            document.getElementById('result').textContent = 'Please answer all questions.';
            return;
        }
        const suggestion = getCareerSuggestion(answers);
        document.getElementById('result').style.display = 'block';
        document.getElementById('result').textContent = `Suggested Careers: ${suggestion}`;
    };
});
