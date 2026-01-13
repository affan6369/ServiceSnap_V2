<template>
  <div>
    <!-- Navbar -->
    <nav class="navbar navbar-expand-lg navbar-success bg-success px-3">
      <a class="navbar-brand fw-bold fs-4" href="/service_provider/dashboard">ServiceSnap: Service Provider
        Dashboard</a>
      <div class="collapse navbar-collapse">
        <ul class="navbar-nav me-auto mb-2 mb-lg-0"></ul>
        <button @click="logout" class="btn btn-danger">Logout</button>
      </div>
    </nav>

    <!-- Container -->
    <div class="container-fluid mt-4">
      <!-- Flash Messages -->
      <div v-if="messages.length" class="mt-4">
        <div v-for="(message, index) in messages" :key="index" class="alert alert-dismissible fade show"
          :class="'alert-' + message.category" role="alert">
          {{ message.text }}
          <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        </div>
      </div>

      <!-- Pending Service Requests -->
      <section>
        <h5>Pending Service Requests</h5>
        <table class="table table-striped table-bordered">
          <thead class="table-dark">
            <tr>
              <th>Customer</th>
              <th>Status</th>
              <th style="width: 200px;">Completion Date</th>
              <th style="width: 200px;">Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="request in pendingRequests" :key="request.id">
              <td>{{ request.customer_name }}/{{ request.customer_address }}</td>
              <td>{{ request.status }}</td>
              <td>{{ formatDate(request.date_of_completion) }}</td>
              <td>
                <div class="d-flex gap-2">
                  <button @click="acceptRequest(request.id)" class="btn btn-success btn-sm">Accept</button>
                  <button @click="rejectRequest(request.id)" class="btn btn-danger btn-sm">Reject</button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </section>

      <!-- Accepted Service Requests -->
      <section>
        <h5>Accepted Service Requests</h5>
        <table class="table table-striped table-bordered">
          <thead class="table-dark">
            <tr>
              <th>Customer</th>
              <th>Status</th>
              <th style="width: 200px;">Completion Date</th>
              <th style="width: 200px;">Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="request in acceptedRequests" :key="request.id">
              <td>{{ request.customer_name }}/{{ request.customer_address }}</td>
              <td>{{ request.status }}</td>
              <td>{{ formatDate(request.date_of_completion) }}</td>
              <td>
                <button @click="completeRequest(request.id)" class="btn btn-primary btn-sm">Complete</button>
              </td>
            </tr>
          </tbody>
        </table>
      </section>
      <!-- Completed Service Requests -->
      <section>
        <h5>Completed Service Requests</h5>
        <table class="table table-striped table-bordered">
          <thead class="table-dark">
            <tr>
              <th>Customer</th>
              <th>Status</th>
              <th style="width: 200px;">Request Date</th>
              <th style="width: 200px;">Completion Date</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="request in completedRequests" :key="request.id">
              <td>{{ request.customer_name }}/{{ request.customer_address }}</td>
              <td>{{ request.status }}</td>
              <td>{{ formatDate(request.date_of_request) }}</td>
              <td>{{ formatDate(request.date_of_completion) }}</td>
            </tr>
          </tbody>
        </table>
      </section>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      messages: [],
      pendingRequests: [],
      acceptedRequests: [],
      completedRequests: [],
    };
  },
  mounted() {
    this.fetchDashboardData();
  },
  methods: {
    async fetchDashboardData() {
      const token = localStorage.getItem('service professional_token');
      const headers = { Authorization: `Bearer ${token}` };

      fetch('http://127.0.0.1:5000/api/service_professional_dashboard', { headers })
        .then((response) => response.json())
        .then((data) => {
          this.pendingRequests = data.pending_requests;
          this.acceptedRequests = data.accepted_requests;
          this.completedRequests = data.completed_requests;
        })
        .catch((error) => {
          console.error('Error fetching services:', error);
        });
    },
    formatDate(date) {
      return new Date(date).toISOString().split('T')[0];
    },
    async acceptRequest(requestId) {
      await this.updateRequestStatus(requestId, 'accept');
    },
    async rejectRequest(requestId) {
      await this.updateRequestStatus(requestId, 'reject');
    },
    async completeRequest(requestId) {
      await this.updateRequestStatus(requestId, 'complete');
    },
    async updateRequestStatus(requestId, action) {
      const token = localStorage.getItem('service professional_token');
      const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

      // Set the URL based on the action type
      let url;
      if (action === 'accept') {
        url = `http://127.0.0.1:5000/api/accept_service_request/${requestId}`;
      } else if (action === 'reject') {
        url = `http://127.0.0.1:5000/api/reject_service_request/${requestId}`;
      } else if (action === 'complete') {
        url = `http://127.0.0.1:5000/api/complete_service_request/${requestId}`;
      } else {
        console.error("Invalid action specified");
        return;
      }

      try {
        const response = await fetch(url, {
          method: 'PATCH',
          headers,
        });
        if (response.ok) {
          this.fetchDashboardData(); 
          alert(`Request ${action}ed successfully`);
        } else {
          alert(`Failed to ${action} request`);
        }
      } catch (error) {
        console.error(`Error updating request:`, error);
      }
    },
    logout() {
      localStorage.removeItem('service professional_token');
      this.$router.push('/login');
    },
  },
};
</script>

<style scoped>
.container-fluid {
  padding-bottom: 100px;
  min-height: 100vh;
  max-height: 100vh;
  overflow-y: auto;
}
</style>
