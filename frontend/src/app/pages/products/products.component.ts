
import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ApiService } from '../../services/api.service';
import { Product, Movement } from '../../models';

@Component({
  selector: 'app-products',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './products.component.html',
  styleUrl: './products.component.css'
})
export class ProductsComponent implements OnInit {
  products: Product[] = [];
  movements: Movement[] = [];
  form: any = { name:'', category:'Bouteilles', unit:'unité', min_quantity:5, current_stock:0 };
  editId: number | null = null;
  moveForm: any = { product_id: null, type:'IN', quantity:1, note:'' };
  msg=''; err='';

  constructor(private api: ApiService) {}
  ngOnInit(){ this.load(); }
  load(){
    this.api.getProducts().subscribe({ next: p => { this.products=p; if(!this.moveForm.product_id && p.length) this.moveForm.product_id=p[0].id; } });
    this.api.getMovements().subscribe({ next: m => this.movements=m.slice(0,15) });
  }
  save(){
    this.err=''; this.msg='';
    const obs = this.editId ? this.api.updateProduct(this.editId, this.form) : this.api.createProduct(this.form);
    obs.subscribe({ next: () => { this.msg = this.editId ? 'Produit mis à jour.' : 'Produit ajouté.'; this.reset(); this.load(); },
      error: e => this.err = e?.error?.detail || 'Erreur lors de l\'enregistrement.' });
  }
  edit(p: Product){ this.editId=p.id; this.form={ name:p.name, category:p.category, unit:p.unit, min_quantity:p.min_quantity, current_stock:p.current_stock }; }
  reset(){ this.editId=null; this.form={ name:'', category:'Bouteilles', unit:'unité', min_quantity:5, current_stock:0 }; }
  remove(p: Product){ if(!confirm('Supprimer '+p.name+' ?')) return; this.api.deleteProduct(p.id).subscribe({ next:()=>this.load() }); }
  saveMove(){
    this.err=''; this.msg='';
    this.api.createMovement({...this.moveForm, quantity: Number(this.moveForm.quantity)}).subscribe({
      next: () => { this.msg='Mouvement enregistré.'; this.moveForm.quantity=1; this.moveForm.note=''; this.load(); },
      error: e => this.err = e?.error?.detail || 'Erreur mouvement.'
    });
  }
  status(p: Product){
    if (p.current_stock <= 0) return {label:'Rupture', cls:'badge-danger'};
    if (p.current_stock <= p.min_quantity) return {label:'Faible', cls:'badge-warn'};
    return {label:'OK', cls:'badge-ok'};
  }
}
