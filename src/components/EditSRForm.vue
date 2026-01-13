<template>
    <nav class="navbar navbar-expand-lg navbar-success bg-success" style="padding-left: 10px; padding-right: 10px;">
        <router-link to="/customer/dashboard" class="navbar-brand fw-bold fs-4">ServiceSnap: Customer
            Dashboard</router-link>
        <div class="collapse navbar-collapse">
            <ul class="navbar-nav me-auto mb-2 mb-lg-0"></ul>
            <button @click="logout" class="btn btn-danger">Logout</button>
        </div>
    </nav>
    <div class="d-flex flex-column justify-content-center align-items-center">
        <div class="container col-md-4 mt-5 bg-light p-4 shadow">
            <h3 class="text-center mb-3">Edit Service Request</h3>
            <form @submit.prevent="submitEditRequest">
                <!-- Service Name (Disabled) -->
                <input type="text" :value="serviceName" disabled readonly class="form-control mb-3" />

                <!-- Select Service Professional -->
                <div class="mb-3">
                    <label for="service_professional_id" class="form-label">Select a Service Professional:</label>
                    <select v-model="selectedProfessional" name="service_professional_id" class="form-select">
                        <option v-for="professional in professionals" :key="professional.id" :value="professional.id"
                            :selected="professional.id === selectedProfessional">
                            {{ professional.name }}-{{ professional.service_type }}
                        </option>
                    </select>
                </div>

                <!-- Completion Date Input -->
                <div class="mb-3">
                    <label for="completion_date" class="form-label">Select Completion Date:</label>
                    <input type="date" v-model="completionDate" name="completion_date" class="form-control" />
                </div>

                <!-- Submit Button -->
                <button type="submit" class="btn btn-success w-100">Edit Request</button>
            </form>
        </div>
    </div>
</template>

<script>
export default {
    data() {
        return {
            serviceName: "",
            professionals: [],
            selectedProfessional: "",
            completionDate: "",
        };
    },
    mounted() {
        this.fetchServiceRequestData();
        this.fetchProfessionals();
    },
    methods: {
        async fetchServiceRequestData() {
            const requestId = this.$route.params.requestId;
            try {
                const response = await fetch(`http://127.0.0.1:5000/api/service_requests/${requestId}`, {
                    headers: { Authorization: `Bearer ${localStorage.getItem("customer_token")}` },
                });
                const data = await response.json();
                this.serviceName = data.service_name;
                this.selectedProfessional = data.service_professional_id;
                this.completionDate = new Date(data.date_of_completion).toISOString().slice(0, 10);
            } catch (error) {
                console.error("Error fetching service request data:", error);
            }
        },
        async fetchProfessionals() {
            try {
                const response = await fetch("http://127.0.0.1:5000/api/professionals", {
                    headers: { Authorization: `Bearer ${localStorage.getItem("customer_token")}` },
                });
                this.professionals = await response.json();
            } catch (error) {
                console.error("Error fetching professionals:", error);
            }
        },
        async submitEditRequest() {
            const token = localStorage.getItem("customer_token");
            const requestData = {
                service_professional_id: this.selectedProfessional,
                completion_date: this.completionDate,
            };

            try {
                const response = await fetch(`http://127.0.0.1:5000/api/service_requests/${this.$route.params.requestId}`, {
                    method: "PUT",
                    headers: {
                        "Content-Type": "application/json",
                        Authorization: `Bearer ${token}`,
                    },
                    body: JSON.stringify(requestData),
                });

                if (response.ok) {
                    alert("Service request updated successfully");
                    this.$router.push("/customer/dashboard");
                } else {
                    alert("Failed to update service request");
                }
            } catch (error) {
                console.error("Error updating service request:", error);
            }
        },
        logout() {
            localStorage.removeItem('customer_token');
            this.$router.push('/login');
        },
    },
};
</script>

<style scoped>
.container {
    max-width: 400px;
}
</style>