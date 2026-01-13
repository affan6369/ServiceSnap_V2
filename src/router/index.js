import { createRouter, createWebHistory } from 'vue-router';
import AdminDashboard from '../components/AdminDashboard.vue';
import Login from '../components/Login.vue';
import Register from '../components/Register.vue';
import Home from '../components/Home.vue';
import CustomerDashboard from '../components/CustomerDashboard.vue';
import CreateService from '../components/CreateService.vue';
import EditService from '../components/EditService.vue';
import ServiceProfessionalDashboard from '../components/ServiceProfessionalDashboard.vue';
import CreateSRForm from '../components/CreateSRForm.vue';
import EditSRForm from '../components/EditSRForm.vue';
import FeedbackForm from '../components/FeedbackForm.vue';


const routes = [
  {
    path: '/admin/dashboard',
    name: 'AdminDashboard',
    component: AdminDashboard
  },
  {
    path: '/customer/dashboard',
    name: 'CustomerDashboard',
    component: CustomerDashboard
  },
  {
    path: '/service_professional/dashboard',
    name: 'ServiceProfessionalDashboard',
    component: ServiceProfessionalDashboard
  },
  {
    path: '/',
    name: 'Home',
    component: Home
  },
  {
    path: '/login',
    name: 'Login',
    component: Login
  },
  {
    path: '/register',
    name: 'Register',
    component: Register
  },
  {
    path: '/admin/service/create',
    name: 'CreateService',
    component: CreateService
  },
  {
    path: '/admin/service/edit/:serviceId',
    name: 'EditService',
    component: EditService
  },
  {
    path: '/customer/service/request/:serviceId',
    name: 'CreateServiceRequest',
    component: CreateSRForm
  },
  {
    path: '/customer/service/request/edit/:requestId',
    name: 'EditServiceRequest',
    component: EditSRForm
  },
  {
    path: '/customer/submit_feedback/:SPId',
    name: 'SubmitFeedback',
    component: FeedbackForm
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
