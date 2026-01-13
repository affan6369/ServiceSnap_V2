<template>
  <div class="d-flex flex-column justify-content-center align-items-center">
    <div class="container col-md-4 mt-5">
      <div v-if="messages.length" class="mt-4">
        <div v-for="(message, index) in messages" :key="index" :class="`alert alert-${message.category} alert-dismissible fade show`" role="alert">
          {{ message.message }}
          <button type="button" class="btn-close" @click="dismissMessage(index)" aria-label="Close"></button>
        </div>
      </div>

      <form @submit.prevent="login" class="bg-light p-3">
        <div class="mb-3">
          <label for="email" class="form-label">Email:</label>
          <input type="email" v-model="email" class="form-control" required />
        </div>
        <div class="mb-3">
          <label for="password" class="form-label">Password:</label>
          <input type="password" v-model="password" class="form-control" required />
        </div>
        <button type="submit" class="btn btn-success w-100">Login</button>
      </form>

      <p class="mt-3 text-center">
        Don't have an account? &nbsp;<router-link to="/register"> Register</router-link>
      </p>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      email: "",
      password: "",
      messages: []
    };
  },
  methods: {
    async login() {
      try {
        const response = await fetch("http://127.0.0.1:5000/api/login", {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            email: this.email,
            password: this.password
          })
        });

        const data = await response.json();
        
        if (response.ok) {
          const token = data.token;
          const userType = data.user_type; 

          localStorage.setItem(`${userType}_token`, `${token}`);
          alert(data.message)
          if (userType === "admin") {
            this.$router.push("/admin/dashboard");
          } else if (userType === "customer") {
            this.$router.push("/customer/dashboard");
          } else {
            this.$router.push("/service_professional/dashboard");
          }
        } else {
          this.messages = [{ category: "danger", message: data.message || "Login failed" }];
        }
      } catch (error) {
        this.messages = [{ category: "danger", message: "Something went wrong. Please try again later." }];
      }
    },
    dismissMessage(index) {
      this.messages.splice(index, 1);
    }
  }
};
</script>

