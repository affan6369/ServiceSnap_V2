<template>
  <div class="container-fluid">
    <div class="d-flex flex-column justify-content-center align-items-center">
      <div class="col-md-5">
        <div v-if="messages.length" class="mt-4">
          <div v-for="(message, index) in messages" :key="index" :class="`alert alert-${message.category} alert-dismissible fade show`" role="alert">
            {{ message.message }}
            <button type="button" class="btn-close" @click="dismissMessage(index)" aria-label="Close"></button>
          </div>
        </div>

        <form @submit.prevent="register" class="bg-light p-3 mt-5">
          <div class="mb-3">
            <label for="name" class="form-label">Name:</label>
            <input type="text" v-model="name" class="form-control" required />
          </div>
          <div class="mb-3">
            <label for="email" class="form-label">Email:</label>
            <input type="email" v-model="email" class="form-control" required />
          </div>
          <div class="mb-3">
            <label for="password" class="form-label">Password:</label>
            <input type="password" v-model="password" class="form-control" required />
          </div>
          <div class="mb-3">
            <label for="address" class="form-label">Address:</label>
            <input type="text" v-model="address" class="form-control" />
          </div>
          <div class="mb-3">
            <label for="user_type" class="form-label">User Type:</label>
            <select v-model="userType" class="form-select" required @change="toggleProfessionalFields">
              <option value="customer">Customer</option>
              <option value="service professional">Service Professional</option>
            </select>
          </div>

          <!-- Professional-specific fields -->
          <div v-if="isProfessional">
            <div class="mb-3">
              <label for="service_type" class="form-label">Service Type:</label>
              <input type="text" v-model="serviceType" class="form-control" />
            </div>
            <div class="mb-3">
              <label for="description" class="form-label">Description:</label>
              <textarea v-model="description" class="form-control"></textarea>
            </div>
          </div>

          <button type="submit" class="btn btn-success w-100">Register</button>
        </form>

        <p class="mt-3 text-center">
          Already have an account? &nbsp;<router-link to="/login">Login</router-link>
        </p>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      name: "",
      email: "",
      password: "",
      address: "",
      userType: "customer",
      serviceType: "",
      description: "",
      messages: [],
      isProfessional: false,
    };
  },
  methods: {
    toggleProfessionalFields() {
      this.isProfessional = this.userType === "service professional";
    },
    async register() {
      const registrationData = {
        name: this.name,
        email: this.email,
        password: this.password,
        address: this.address,
        user_type: this.userType,
      };

      if (this.isProfessional) {
        registrationData.service_type = this.serviceType;
        registrationData.description = this.description;
      }

      try {
        const response = await fetch("http://127.0.0.1:5000/api/register", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify(registrationData),
        });

        const data = await response.json();
        if (response.ok) {
          this.$router.push("/login");
        } else {
          this.messages = [{ category: "danger", message: data.message || "Registration failed" }];
        }
      } catch (error) {
        this.messages = [{ category: "danger", message: "Something went wrong. Please try again later." }];
      }
    },
    dismissMessage(index) {
      this.messages.splice(index, 1);
    },
  },
};
</script>

