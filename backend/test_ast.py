from ast_analyzer import analyze_javascript

sample_code = """
import React from 'react';

function loginUser(email, password) {
    return authenticate(email, password);
}

const fetchUsers = () => {
    return getUsers();
};

class UserManager {
    getUser() {
        return loginUser("test", "123");
    }
}
"""

result = analyze_javascript("sample.js", sample_code)

print(result)