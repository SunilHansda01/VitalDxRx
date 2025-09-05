import { Injectable } from '@angular/core';

@Injectable({
  providedIn: 'root'
})
export class FileTransferService {
  files: {
    test: File[];
    history: File[];
    prescriptions: File[];
  } = { test: [], history: [], prescriptions: [] };
}
