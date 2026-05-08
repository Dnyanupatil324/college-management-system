const loginForm = document.getElementById('loginForm');

loginForm.addEventListener('submit', async (e) => {

    e.preventDefault();

    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;
    const role = document.getElementById('role').value;

    const response = await fetch('/api/auth/login', {

        method: 'POST',

        headers: {
            'Content-Type': 'application/json'
        },

        body: JSON.stringify({
            email,
            password,
            role
        })
    });

    const data = await response.json();

    if(response.ok){

        localStorage.setItem('token', data.token);

        if(role === 'student'){
            window.location.href = '/student/dashboard';
        }

        if(role === 'teacher'){
            window.location.href = '/teacher/dashboard';
        }

        if(role === 'admin'){
            window.location.href = '/admin/dashboard';
        }

    }else{
        alert(data.error);
    }
});