export interface DesignSpec {
  jewelry_type: string;
  metal: string;
  stone: string;
  style: string;
  budget?: string;
  estimated_weight?: string;
  ring_size?: string;
  carat?: number;
  band_style?: string;
  polish?: string;
  engraving?: string;
  occasion?: string;
  free_text?: string;
}

export interface ImageVariant {
  id: string;
  title: string;
  url: string;
  type: string; // "photoreal" | "angle_view"
  metadata?: Record<string, any>;
}

export interface PriceBreakdown {
  gold_price: string;
  diamond_price: string;
  making_charge: string;
  customization_fee?: string;
  certification?: string;
  tax: string;
  delivery: string;
  total: string;
  currency: string;
  _raw?: {
    gold_price: number;
    diamond_price: number;
    making_charge: number;
    customization_fee: number;
    certification: number;
    tax: number;
    delivery: number;
    total: number;
  };
}

export interface GenerateResponse {
  design_spec: DesignSpec;
  images: ImageVariant[];
  prompt: string;
  metadata: Record<string, any>;
  price?: PriceBreakdown;
}

export interface ChatResponse {
  reply: string;
  next_questions: string[];
  metadata: Record<string, any>;
}

export interface HistoryItem {
  design_id: string;
  title: string;
  jewelry_type: string;
  prompt: string;
  created_at: string;
  favorite: boolean;
  total_price?: string;
}
