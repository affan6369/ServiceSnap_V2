<template>
  <nav class="navbar navbar-expand-lg navbar-success bg-success" style="padding-left: 10px; padding-right: 10px;">
    <router-link to="/customer/dashboard" class="navbar-brand fw-bold fs-4">ServiceSnap: Customer
      Dashboard</router-link>
    <div class="collapse navbar-collapse">
      <ul class="navbar-nav me-auto mb-2 mb-lg-0"></ul>
      <input v-model="searchKey" type="text" class="form-control" placeholder="Search Services..." style="width: 220px; margin-right: 50px;"/>
      <button @click="logout" class="btn btn-danger">Logout</button>
    </div>
  </nav>

  <div class="container-fluid mt-4">
    <h5>Available Services</h5>
    <table class="table table-striped table-hover">
      <thead class="table-dark">
        <tr>
          <th>Service</th>
          <th>Description</th>
          <th>Price</th>
          <th style="width: 150px;">Actions</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="service in searchedServices" :key="service.id">
          <td>{{ service.name }}</td>
          <td>{{ service.description }}</td>
          <td>${{ service.price }}</td>
          <td>
            <button @click="requestService(service.id)" class="btn btn-primary btn-sm">
              Request Service
            </button>
          </td>
        </tr>
      </tbody>
    </table>

    <h5>Your Service Requests</h5>
    <table class="table table-striped table-hover">
      <thead class="table-dark">
        <tr>
          <th>Service</th>
          <th>Status</th>
          <th>Service Professional</th>
          <th>Completion Date</th>
          <th style="width: 150px;">Actions</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="request in serviceRequests" :key="request.id">
          <td>{{ request.service_name }}</td>
          <td>{{ request.status }}</td>
          <td>{{ request.service_professional_name }}</td>
          <td>{{ formatDate(request.date_of_completion) }}</td>
          <td v-if="request.status === 'Completed'">
            <button @click="submitFeedback(request.service_professional_id)" class="btn btn-warning btn-sm">
              Feedback
            </button>
          </td>
          <td v-else class="d-flex gap-2">
            <button @click="editServiceRequest(request.id)" class="btn btn-success btn-sm">
              Edit
            </button>
            <button @click="deleteServiceRequest(request.id)" class="btn btn-danger btn-sm">
              Delete
            </button>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script>
export default {
  data() {
    return {
      services: [],
      serviceRequests: [],
      searchKey: '',
    };
  },
  computed: {
    searchedServices() {
      return this.services.filter(service => service.name.toLowerCase().includes(this.searchKey.toLowerCase()));
    },
  },
  methods: {
    fetchData() {
      const token = localStorage.getItem('customer_token');
      const headers = { Authorization: `Bearer ${token}` };

      fetch('http://127.0.0.1:5000/api/services', { headers })
        .then((response) => response.json())
        .then((data) => {
          this.services = data;
        })
        .catch((error) => {
          console.error('Error fetching services:', error);
        });

      fetch('http://127.0.0.1:5000/api/service_requests', { headers })
        .then((response) => response.json())
        .then((data) => {
          this.serviceRequests = data;
        })
        .catch((error) => {
          console.error('Error fetching service requests:', error);
        });
    },
    formatDate(date) {
      return new Date(date).toISOString().split('T')[0];
    },
    requestService(serviceId) {
      this.$router.push(`/customer/service/request/${serviceId}`);
    },
    submitFeedback(professionalId) {
      this.$router.push(`/customer/submit_feedback/${professionalId}`);
    },
    editServiceRequest(requestId) {
      this.$router.push(`/customer/service/request/edit/${requestId}`);
    },
    deleteServiceRequest(requestId) {
      const token = localStorage.getItem('customer_token');
      const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

      fetch(`http://127.0.0.1:5000/api/delete_service_request/${requestId}`, {
        method: 'DELETE',
        headers,
      })
        .then((response) => {
          if (response.ok) {
            this.fetchData();
          } else {
            console.error('Error deleting service request');
          }
        })
        .catch((error) => {
          console.error('Error deleting service request:', error);
        });
    },
    logout() {
      localStorage.removeItem('customer_token');
      this.$router.push('/login');
    },
  },
  mounted() {
    this.fetchData();
  },
};
</script>

<style scoped>
.table {
  margin-bottom: 30px;
}
</style>
