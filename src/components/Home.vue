<template>
    <div class="d-flex flex-column justify-content-center align-items-center vh-100">
        <div class="container text-center">
            <h1 class="mb-4">Welcome to the ServiceSnap Platform</h1>
            <div>
                <router-link to="/register" class="btn btn-primary me-2">Register</router-link>
                <router-link to="/login" class="btn btn-secondary">Login</router-link>
            </div>
        </div>
    </div>
</template>

<script>
export default {
    name: 'Home',
};
</script>