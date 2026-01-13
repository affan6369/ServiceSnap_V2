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
            <h3 class="text-center mb-3">Submit Feedback</h3>
            <form @submit.prevent="submitFeedback">
                <!-- Feedback Text -->
                <div class="mb-3">
                    <label for="feedback_text">Your Feedback:</label>
                    <textarea v-model="feedbackText" required class="form-control mb-3" rows="4"></textarea>
                </div>

                <!-- Submit Button -->
                <button type="submit" class="btn btn-success w-100">Submit</button>
            </form>
        </div>
    </div>
</template>

<script>
export default {
    data() {
        return {
            feedbackText: ""
        };
    },
    methods: {
        async submitFeedback() {
            const token = localStorage.getItem("customer_token");
            try {
                const response = await fetch(
                    `http://127.0.0.1:5000/api/submit_feedback/${this.$route.params.SPId}`,
                    {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json",
                            Authorization: `Bearer ${token}`
                        },
                        body: JSON.stringify({ feedback_text: this.feedbackText })
                    }
                );

                if (response.ok) {
                    alert("Feedback submitted successfully");
                    this.$router.push("/customer/dashboard");
                } else {
                    alert("Failed to submit feedback");
                }
            } catch (error) {
                console.error("Error submitting feedback:", error);
            }
        },
        logout() {
            localStorage.removeItem('customer_token');
            this.$router.push('/login');
        },
    }
};
</script>
