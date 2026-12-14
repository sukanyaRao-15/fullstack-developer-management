import { FormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';
import { AuthService } from '../../services/auth.service';
import { Component, EventEmitter, Output } from '@angular/core';

@Component({
  selector: 'app-register',
  standalone: true,
  imports: [FormsModule, CommonModule],
  templateUrl: './register.component.html',
  styleUrl: './register.component.css',
})
export class RegisterComponent {
  username = '';
  email = '';
  password = '';
  confirmPassword = '';

  successMessage = '';
  errorMessage = '';
  @Output() backToLogin = new EventEmitter<void>();

  constructor(private authService: AuthService) {}

  register(): void {
    this.successMessage = '';
    this.errorMessage = '';
    if (this.username.trim().length < 3) {
      this.errorMessage = 'Username must contain at least 3 characters';
      return;
    }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(this.email)) {
      this.errorMessage = 'Please enter a valid email address';
      return;
    }

    if (this.password.length < 8) {
      this.errorMessage = 'Password must contain at least 8 characters';
      return;
    }
    if (this.password !== this.confirmPassword) {
      this.errorMessage = 'Passwords do not match';
      return;
    }

    const user = {
      username: this.username,
      email: this.email,
      password: this.password,
    };

    this.authService.register(user).subscribe({
      next: () => {
        this.successMessage = 'Registration successful! Please login.';
        this.username = '';
        this.email = '';
        this.password = '';
        this.confirmPassword = '';
        setTimeout(() => {
          this.backToLogin.emit();
        }, 2000);
      },
      error: (error) => {
        this.errorMessage =
          error.error?.detail || 'Registration failed. Please try again.';
      },
    });
  }
}
