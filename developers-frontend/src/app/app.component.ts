import { Component, EventEmitter, OnInit, Output } from '@angular/core';
import { DevelopersService, Developer } from './services/developers.service';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClientModule } from '@angular/common/http';
import { RegisterComponent } from './components/register/register.component';
import {
  Subject,
  debounceTime,
  distinctUntilChanged,
  switchMap,
  catchError,
  of,
  takeUntil,
  merge,
  map,
} from 'rxjs';
import { OnDestroy } from '@angular/core';
import { FileUploadComponent } from './file-upload/file-upload.component';
import { LoginComponent } from './components/login/login.component';
import { AuthService } from './services/auth.service';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    FileUploadComponent,
    LoginComponent,
    RegisterComponent,
  ],
  templateUrl: './app.component.html',
  styleUrl: './app.component.css',
})
export class AppComponent implements OnInit, OnDestroy {
  searchText: string = '';
  errorMessage = '';
  newDeveloper = {
    name: '',
    skill: '',
    experience: 0,
  };
  developers: Developer[] = [];
  successMessage = '';
  isEditMode = false;
  selectedDeveloperId: number | null = null;
  searchTerm: string = '';
  currentPage: number = 1;
  pageSize: number = 5;
  totalRecords: number = 0;
  totalPages: number = 0;
  sortBy: string = 'id';
  sortOrder: string = 'asc';
  currentUserRole: string = '';
  showRegister = false;

  private searchSubject = new Subject<string>();
  private destroy$ = new Subject<void>();
  private pageSubject = new Subject<number>();

  isLoggedIn = !!localStorage.getItem('access_token');

  constructor(
    private developersService: DevelopersService,
    private authService: AuthService,
  ) {}

  ngOnInit(): void {
    if (this.isLoggedIn) {
      this.authService.getCurrentUser().subscribe({
        next: (user) => {
          this.currentUserRole = user.role;
          this.loadDevelopers();
        },
        error: () => {
          this.logout();
        },
      });
    }
  }

  loadDevelopers(): void {
    const search$ = this.searchSubject.pipe(
      debounceTime(300),
      distinctUntilChanged(),
      map((search) => {
        this.searchTerm = search;

        return {
          search: search,
          page: 1,
        };
      }),
    );

    const page$ = this.pageSubject.pipe(
      map((page) => {
        return {
          search: this.searchTerm,
          page: page,
        };
      }),
    );

    merge(search$, page$)
      .pipe(
        switchMap((request) => {
          this.errorMessage = '';

          return this.developersService
            .getDevelopers(
              request.search,
              request.page,
              this.pageSize,
              this.sortBy,
              this.sortOrder,
            )
            .pipe(
              catchError((error) => {
                this.errorMessage =
                  'Could not load developers. Please try again.';

                return of({
                  developers: [],
                  total_records: 0,
                  total_pages: 0,
                  page: request.page,
                  limit: this.pageSize,
                });
              }),
            );
        }),
        takeUntil(this.destroy$),
      )
      .subscribe({
        next: (response) => {
          if (
            response.total_pages > 0 &&
            response.page > response.total_pages
          ) {
            this.pageSubject.next(response.total_pages);
            return;
          }
          this.developers = response.developers;
          this.totalRecords = response.total_records;
          this.totalPages = response.total_pages;
          this.currentPage = response.page;
        },
      });
    this.pageSubject.next(1);
    this.searchDevelopers();
  }

  onLoginSuccess(): void {
    this.isLoggedIn = true;

    this.authService.getCurrentUser().subscribe({
      next: (user) => {
        this.currentUserRole = user.role;
        this.loadDevelopers();
      },
      error: (error) => {
        console.error('Could not fetch user details:', error);
        this.logout();
      },
    });
  }

  logout(): void {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');

    this.isLoggedIn = false;
    this.currentUserRole = '';
    this.developers = [];
    this.searchText = '';
    this.successMessage = '';
    this.errorMessage = '';
  }

  get filteredDevelopers() {
    const search = this.searchText.toLowerCase().trim();

    return this.developers.filter(
      (developer) =>
        developer.name.toLowerCase().includes(search) ||
        developer.skill.toLowerCase().includes(search),
    );
  }

  addDeveloper(): void {
    if (this.newDeveloper.experience >= 0) {
      this.developersService.addDeveloper(this.newDeveloper).subscribe({
        next: (response) => {
          this.successMessage = 'Developer added successfully!';

          this.refreshDevelopers();

          this.newDeveloper = {
            name: '',
            skill: '',
            experience: 0,
          };
        },
        error: (error) => {
          console.error('Error adding developer:', error);
          if (error.status === 0) {
            this.errorMessage = 'Cannot connect to server';
          } else if (error.status === 409) {
            this.errorMessage = 'Developer already exists';
          } else if (error.status === 422) {
            this.errorMessage = 'Please enter valid details';
          } else {
            this.errorMessage = 'Something went wrong';
          }
        },
      });
    } else {
      this.errorMessage = 'experience should not be less than zero';
    }
  }

  editDeveloper(developer: Developer): void {
    this.isEditMode = true;
    this.selectedDeveloperId = developer.id!;

    this.newDeveloper = {
      name: developer.name,
      skill: developer.skill,
      experience: developer.experience,
    };
  }

  saveDeveloper(): void {
    if (this.selectedDeveloperId === null) {
      return;
    }

    this.developersService
      .updateDeveloper(this.selectedDeveloperId, this.newDeveloper)
      .subscribe({
        next: (response) => {
          this.successMessage = 'Developer updated successfully!';
          this.refreshDevelopers();

          this.isEditMode = false;
          this.selectedDeveloperId = null;
          this.newDeveloper = { name: '', skill: '', experience: 0 };
        },
        error: (error) => console.error(error),
      });
  }

  deleteDeveloper(id: number): void {
    if (confirm('Are you sure you want to delete this developer?')) {
      this.developersService.deleteDeveloper(id).subscribe({
        next: () => {
          this.refreshDevelopers();
          this.successMessage = 'Developer deleted successfully!';
        },
        error: (error) => {
          console.error('Error deleting developer:', error);
          this.errorMessage = 'Could not delete developer.';
        },
      });
    }
  }

  searchDevelopers(): void {
    this.searchSubject.next(this.searchText);
  }

  clearSearch(): void {
    this.searchText = '';

    this.searchDevelopers();
  }

  nextPage(): void {
    if (this.currentPage < this.totalPages) {
      this.pageSubject.next(this.currentPage + 1);
    }
  }

  previousPage(): void {
    if (this.currentPage > 1) {
      this.pageSubject.next(this.currentPage - 1);
    }
  }

  refreshDevelopers(): void {
    this.pageSubject.next(this.currentPage);
  }

  sortDevelopers(column: string): void {
    if (this.sortBy === column) {
      this.sortOrder = this.sortOrder === 'asc' ? 'desc' : 'asc';
    } else {
      this.sortBy = column;
      this.sortOrder = 'asc';
    }

    this.pageSubject.next(1);
  }

  goToRegister(): void {
    this.showRegister = true;
  }

  backToLogin(): void {
    this.showRegister = false;
  }

  ngOnDestroy(): void {
    this.destroy$.next();
    this.destroy$.complete();
  }
}
