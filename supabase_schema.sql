-- Enable PostGIS for location features (optional but recommended for advanced distance calc)
create extension if not exists postgis;

-- 1. PROFILES (Base user info)
create table public.profiles (
  id uuid references auth.users not null primary key,
  email text,
  full_name text,
  phone_number text unique,
  role text check (role in ('donor', 'hospital', 'admin')),
  avatar_url text,
  created_at timestamp with time zone default timezone('utc'::text, now()) not null
);

-- 2. DONOR PROFILES (Specific blood details)
create table public.donor_details (
  user_id uuid references public.profiles(id) primary key,
  blood_group text check (blood_group in ('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-')),
  date_of_birth date,
  last_donation_date date,
  gender text,
  weight_kg float,
  latitude float,
  longitude float,
  availability_status text default 'available' check (availability_status in ('available', 'busy', 'offline')),
  fcm_token text -- For push notifications
);

-- 3. HOSPITAL PROFILES
create table public.hospital_details (
  user_id uuid references public.profiles(id) primary key,
  hospital_name text not null,
  address text,
  license_number text,
  latitude float,
  longitude float,
  is_verified boolean default false
);

-- 4. EMERGENCY REQUESTS
create table public.requests (
  id uuid default uuid_generate_v4() primary key,
  requester_id uuid references public.profiles(id),
  blood_group_needed text not null,
  units_needed int default 1,
  urgency_level text check (urgency_level in ('critical', 'high', 'normal')),
  status text default 'pending' check (status in ('pending', 'accepted', 'fulfilled', 'cancelled')),
  latitude float not null,
  longitude float not null,
  description text,
  created_at timestamp with time zone default timezone('utc'::text, now()) not null
);

-- 5. DONATIONS / MATCHES
create table public.donations (
  id uuid default uuid_generate_v4() primary key,
  request_id uuid references public.requests(id),
  donor_id uuid references public.profiles(id),
  status text default 'accepted' check (status in ('accepted', 'on_way', 'arrived', 'completed', 'cancelled')),
  eta_minutes int,
  created_at timestamp with time zone default timezone('utc'::text, now()) not null
);

-- RLS Policies (Basic Setup)
alter table public.profiles enable row level security;
alter table public.donor_details enable row level security;
alter table public.requests enable row level security;

-- Policy: Public profiles are viewable by everyone (authenticated)
create policy "Public profiles are viewable by everyone"
  on public.profiles for select
  using ( auth.role() = 'authenticated' );

-- Policy: Users can insert their own profile
create policy "Users can insert their own profile"
  on public.profiles for insert
  with check ( auth.uid() = id );

-- Policy: Users can update own profile
create policy "Users can update own profile"
  on public.profiles for update
  using ( auth.uid() = id );
