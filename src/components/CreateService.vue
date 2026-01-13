<template>
    <nav class="navbar navbar-expand-lg navbar-success bg-success" style="padding-left: 10px; padding-right: 10px;">
        <router-link to="/admin/dashboard" class="navbar-brand fw-bold fs-4">ServiceSnap: Admin Dashboard</router-link>
        <div class="collapse navbar-collapse">
            <ul class="navbar-nav me-auto mb-2 mb-lg-0"></ul>
            <router-link to="/admin/service/create" class="btn btn-primary" style="margin-right: 5px;">Add
                Service</router-link>
            <button @click="logout" class="btn btn-danger">Logout</button>
        </div>
    </nav>
    <div class="container-fluid mt-4">
        <div class="d-flex flex-column justify-content-center align-items-center">
            <div class="col-md-4 mt-5 bg-light p-4">
                <form @submit.prevent="createService">
                    <h3>Create New Service</h3>
                    <div class="mb-3">
                        <label for="name">Name:</label>
                        <input type="text" v-model="serviceData.name" class="form-control" required />
                    </div>
                    <div class="mb-3">
                        <label for="description">Description:</label>
                        <input type="text" v-model="serviceData.description" class="form-control" />
                    </div>
                    <div class="mb-3">
                        <label for="price">Price:</label>
                        <input type="number" v-model="serviceData.price" step="100" class="form-control" required />
                    </div>
                    <button type="submit" class="btn btn-success">Create</button>
                </form>
            </div>
        </div>
    </div>
</template>

<script>
export default {
    data() {
        return {
            serviceData: {
                name: '',
                description: '',
                price: 0,
            },
        };
    },
    methods: {
        createService() {
            const token = localStorage.getItem('admin_token');
            const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

            fetch('http://127.0.0.1:5000/api/service', {
                method: 'POST',
                headers,
                body: JSON.stringify(this.serviceData),
            })
                .then((response) => {
                    if (response.ok) {
                        alert('Service created successfully');
                        this.$router.push('/admin/dashboard'); // Redirect to the services page after creation
                    } else {
                        alert('Failed to create service');
                    }
                })
                .catch((error) => {
                    console.error('Error creating service:', error);
                });
        },
        logout() {
            localStorage.removeItem('admin_token');
            this.$router.push('/login');
        },
    },
};
</script>
