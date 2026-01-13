<template>
  <nav class="navbar navbar-expand-lg navbar-success bg-success" style="padding-left: 10px; padding-right: 10px;">
    <router-link to="/admin/dashboard" class="navbar-brand fw-bold fs-4">ServiceSnap: Admin Dashboard</router-link>
    <div class="collapse navbar-collapse">
      <ul class="navbar-nav me-auto mb-2 mb-lg-0"></ul>
      <router-link to="/admin/service/create" class="btn btn-primary" style="margin-right: 10px;">Add
        Service</router-link>
      <button @click="logout" class="btn btn-danger">Logout</button>
    </div>
  </nav>
  <div class="container-fluid mt-3">
    <h5>Services</h5>
    <table class="table table-striped table-border">
      <thead class="table-dark">
        <tr>
          <th style="width: 20px;">ID</th>
          <th>Name</th>
          <th>Description</th>
          <th>Price</th>
          <th style="width: 150px;">Actions</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="service in services" :key="service.id">
          <td>{{ service.id }}</td>
          <td>{{ service.name }}</td>
          <td>{{ service.description }}</td>
          <td>${{ service.price }}</td>
          <td class="d-flex gap-2">
            <router-link :to="{ name: 'EditService', params: { serviceId: service.id } }"
              class="btn btn-success btn-sm">Edit</router-link>
            <button class="btn btn-danger btn-sm" @click="deleteService(service.id)">Delete</button>
          </td>
        </tr>
      </tbody>
    </table>

    <h5>Service Professionals</h5>
    <table class="table table-striped">
      <thead class="table-dark">
        <tr>
          <th style="width: 20px;">ID</th>
          <th>Name</th>
          <th>Service Type</th>
          <th>Description</th>
          <th>Feedbacks</th>
          <th>Status</th>
          <th style="width: 150px;">Actions</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="professional in professionals" :key="professional.id">
          <td>{{ professional.id }}</td>
          <td>{{ professional.name }}</td>
          <td>{{ professional.service_type }}</td>
          <td>{{ professional.description }}</td>
          <td>
            <ul>
              <li v-for="feedback in professional.feedbacks" :key="feedback.id">{{ feedback.feedback_text }}</li>
            </ul>
          </td>
          <td>{{ professional.status }}</td>
          <td>
            <button class="btn btn-sm" :class="professional.status === 'Active' ? 'btn-danger' : 'btn-success'"
              @click="toggleProfessionalStatus(professional.id, professional.status)">
              {{ professional.status === 'Blocked' ? 'Unblock' : professional.status === 'Inactive' ? 'Approve' :
              'Block' }}
            </button>

          </td>
        </tr>
      </tbody>
    </table>

    <h5>Customers</h5>
    <table class="table table-striped">
      <thead class="table-dark">
        <tr>
          <th style="width: 20px;">ID</th>
          <th>Name</th>
          <th>Address</th>
          <th>Status</th>
          <th style="width: 150px;">Actions</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="customer in customers" :key="customer.id">
          <td>{{ customer.id }}</td>
          <td>{{ customer.name }}</td>
          <td>{{ customer.address }}</td>
          <td>{{ customer.status }}</td>
          <td>
            <button class="btn btn-sm" :class="customer.status === 'Blocked' ? 'btn-success' : 'btn-danger'"
              @click="toggleCustomerStatus(customer.id, customer.status)">{{ customer.status === 'Blocked' ? 'Unblock' :
                'Block' }}</button>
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
      professionals: [],
      customers: [],
    };
  },
  methods: {
    fetchAdminData() {
      const token = localStorage.getItem('admin_token'); // Get the token from localStorage

      // Set headers with Authorization token
      const headers = {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      };

      Promise.all([
        fetch('http://127.0.0.1:5000/api/services', {
          headers: headers
        }).then(res => res.json()),
        fetch('http://127.0.0.1:5000/api/admin/dashboard', {
          headers: headers
        }).then(res => res.json())
      ]).then(([services, data]) => {
        this.services = services;
        this.professionals = data.professionals;
        this.customers = data.customers;
      }).catch(error => {
        console.error('Error fetching admin data:', error);
      });
    },

    deleteService(serviceId) {
      fetch(`http://127.0.0.1:5000/api/delete_service/${serviceId}`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('admin_token')}`
        }
      }).then(res => {
        if (res.ok) {
          this.fetchAdminData();
        }
      });
    },
    toggleProfessionalStatus(userId, currentStatus) {
      const endpoint = currentStatus === 'Blocked' || currentStatus === 'Inactive' ? 'http://127.0.0.1:5000/api/approve_professional' : 'http://127.0.0.1:5000/api/block_professional';
      fetch(`${endpoint}/${userId}`, {
        method: 'PATCH',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('admin_token')}`
        }
      }).then(res => {
        if (res.ok) {
          this.fetchAdminData(); // Refresh data after toggling status
        }
      });
    },
    toggleCustomerStatus(userId, currentStatus) {
      const endpoint = currentStatus === 'Blocked' ? 'http://127.0.0.1:5000/api/unblock_customer' : 'http://127.0.0.1:5000/api/block_customer';
      fetch(`${endpoint}/${userId}`, {
        method: 'PATCH',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('admin_token')}`
        }
      }).then(res => {
        if (res.ok) {
          this.fetchAdminData(); // Refresh data after toggling status
        }
      });
    },
    logout() {
      localStorage.removeItem('admin_token');
      this.$router.push('/login');
    },
  },
  mounted() {
    this.fetchAdminData();
  }
};
</script>
