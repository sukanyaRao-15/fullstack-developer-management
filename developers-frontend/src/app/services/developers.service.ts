
import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';

export interface Developer {
  id?: number;
  name: string;
  skill: string;
  experience: number;
}

export interface PaginationResponse {
  developers: Developer[];
  total_records: number;
  total_pages: number;
  page: number;
  limit: number;
}

@Injectable({
  providedIn: 'root'
})
export class DevelopersService {

  private apiUrl = `${environment.apiUrl}/db/developers`;

  constructor(private http: HttpClient) {}

getDevelopers(search: string = '',page: number = 1,
  limit: number = 5, sortBy: string = 'id',
  sortOrder: string = 'asc'): Observable<PaginationResponse> {
   return this.http.get<PaginationResponse>(this.apiUrl, {
    params: { search: search,page: page,
        limit: limit, sort_by:sortBy, sort_order:sortOrder }
  });
}

addDeveloper(developer: Developer): Observable<any> {
  return this.http.post(this.apiUrl, developer);
}

updateDeveloper(id: number, developer: Developer): Observable<any> {
  return this.http.put(`${this.apiUrl}/${id}`, developer);
}

deleteDeveloper(id: number): Observable<any> {
  return this.http.delete(`${this.apiUrl}/${id}`);
}


}
