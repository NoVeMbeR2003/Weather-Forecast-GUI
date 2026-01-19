import requests
import json
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import threading

class WeatherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Forecast Application")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f8ff')
        
        # API Configuration
        self.base_url = "http://api.weatherapi.com/v1/current.json"
        self.api_key = "ef2ee5dc807046aebed72813261501"
        
        # Retry configuration
        self.max_retries = 3
        
        # Style configuration
        self.setup_styles()
        
        # Create GUI
        self.create_widgets()
        
    def setup_styles(self):
        """Configure styles for the application"""
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Configure colors
        self.bg_color = '#f0f8ff'
        self.primary_color = '#4a90e2'
        self.secondary_color = '#7cb342'
        
    def create_widgets(self):
        """Create all GUI widgets"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = tk.Label(main_frame, text="🌤️ Weather Forecast App", 
                              font=('Arial', 24, 'bold'), bg=self.bg_color,
                              fg=self.primary_color)
        title_label.pack(pady=(0, 20))
        
        # Search Frame
        search_frame = ttk.Frame(main_frame)
        search_frame.pack(fill=tk.X, pady=10)
        
        # Location input
        tk.Label(search_frame, text="Enter Location:", 
                font=('Arial', 12), bg=self.bg_color).pack(side=tk.LEFT, padx=(0, 10))
        
        self.location_var = tk.StringVar()
        self.location_entry = ttk.Entry(search_frame, textvariable=self.location_var, 
                                       font=('Arial', 12), width=30)
        self.location_entry.pack(side=tk.LEFT, padx=(0, 20))
        self.location_entry.bind('<Return>', lambda e: self.fetch_weather())
        
        # Example locations
        tk.Label(search_frame, text="Examples: London, New York, Tokyo, Paris", 
                font=('Arial', 10), bg=self.bg_color, fg='#666').pack(side=tk.LEFT)
        
        # Buttons Frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=10)
        
        # Fetch button
        self.fetch_btn = ttk.Button(button_frame, text="Get Weather", 
                                   command=self.fetch_weather,
                                   style='Accent.TButton')
        self.fetch_btn.pack(side=tk.LEFT, padx=5)
        
        # Clear button
        clear_btn = ttk.Button(button_frame, text="Clear", 
                              command=self.clear_data)
        clear_btn.pack(side=tk.LEFT, padx=5)
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.pack(fill=tk.X, pady=10)
        
        # Status label
        self.status_var = tk.StringVar(value="Ready")
        self.status_label = tk.Label(main_frame, textvariable=self.status_var,
                                    font=('Arial', 10), bg=self.bg_color,
                                    fg='#666')
        self.status_label.pack(pady=5)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Current Weather Tab
        self.current_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.current_frame, text="Current Weather")
        self.setup_current_tab()
        
        # Location Details Tab
        self.location_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.location_frame, text="Location Details")
        self.setup_location_tab()
        
        # Air Quality Tab
        self.air_quality_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.air_quality_frame, text="Air Quality")
        self.setup_air_quality_tab()
        
        # Custom styling
        self.style.configure('Accent.TButton', font=('Arial', 11, 'bold'),
                           background=self.primary_color, foreground='white')
        
    def setup_current_tab(self):
        """Setup current weather tab"""
        # Create a frame with grid layout
        frame = ttk.Frame(self.current_frame, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Temperature display (large)
        self.temp_label = tk.Label(frame, text="--°C", font=('Arial', 48, 'bold'),
                                  bg=self.bg_color, fg=self.primary_color)
        self.temp_label.grid(row=0, column=0, columnspan=2, pady=20)
        
        # Weather condition
        self.condition_label = tk.Label(frame, text="Condition: --", 
                                       font=('Arial', 14), bg=self.bg_color)
        self.condition_label.grid(row=1, column=0, columnspan=2, pady=5)
        
        # Weather icon
        self.icon_label = tk.Label(frame, text="🌤️", font=('Arial', 32),
                                  bg=self.bg_color)
        self.icon_label.grid(row=0, column=2, rowspan=2, padx=20)
        
        # Weather details grid
        details = [
            ("Feels Like", "feelslike_c"),
            ("Humidity", "humidity"),
            ("Wind Speed", "wind_kph"),
            ("Wind Direction", "wind_dir"),
            ("Pressure", "pressure_mb"),
            ("Precipitation", "precip_mm"),
            ("Cloud Cover", "cloud"),
            ("Visibility", "vis_km"),
            ("UV Index", "uv"),
            ("Last Updated", "last_updated")
        ]
        
        for i, (label, key) in enumerate(details):
            row = i // 2 + 2
            col = (i % 2) * 2
            
            # Label
            tk.Label(frame, text=f"{label}:", font=('Arial', 11, 'bold'),
                    bg=self.bg_color).grid(row=row, column=col, 
                                          sticky=tk.W, padx=10, pady=5)
            
            # Value
            var = tk.StringVar(value="--")
            tk.Label(frame, textvariable=var, font=('Arial', 11),
                    bg=self.bg_color).grid(row=row, column=col+1,
                                          sticky=tk.W, pady=5)
            
            # Store reference
            setattr(self, f"current_{key}", var)
    
    def setup_location_tab(self):
        """Setup location details tab"""
        frame = ttk.Frame(self.location_frame, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        location_details = [
            ("Name", "name"),
            ("Region", "region"),
            ("Country", "country"),
            ("Latitude", "lat"),
            ("Longitude", "lon"),
            ("Timezone", "tz_id"),
            ("Local Time", "localtime")
        ]
        
        for i, (label, key) in enumerate(location_details):
            # Label
            tk.Label(frame, text=f"{label}:", font=('Arial', 11, 'bold'),
                    bg=self.bg_color).grid(row=i, column=0, 
                                          sticky=tk.W, padx=10, pady=8)
            
            # Value
            var = tk.StringVar(value="--")
            tk.Label(frame, textvariable=var, font=('Arial', 11),
                    bg=self.bg_color, wraplength=400, justify=tk.LEFT).grid(
                row=i, column=1, sticky=tk.W, pady=8)
            
            # Store reference
            setattr(self, f"location_{key}", var)
    
    def setup_air_quality_tab(self):
        """Setup air quality tab"""
        frame = ttk.Frame(self.air_quality_frame, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        aq_indicators = [
            ("Carbon Monoxide", "co", "μg/m³"),
            ("Ozone", "o3", "μg/m³"),
            ("Nitrogen Dioxide", "no2", "μg/m³"),
            ("Sulphur Dioxide", "so2", "μg/m³"),
            ("PM2.5", "pm2_5", "μg/m³"),
            ("PM10", "pm10", "μg/m³"),
            ("US - EPA Index", "us-epa-index", ""),
            ("GB - Defra Index", "gb-defra-index", "")
        ]
        
        for i, (label, key, unit) in enumerate(aq_indicators):
            row = i // 2
            col = (i % 2) * 2
            
            # Label
            tk.Label(frame, text=f"{label}:", font=('Arial', 11, 'bold'),
                    bg=self.bg_color).grid(row=row, column=col,
                                          sticky=tk.W, padx=10, pady=8)
            
            # Value
            var = tk.StringVar(value="--")
            tk.Label(frame, textvariable=var, font=('Arial', 11),
                    bg=self.bg_color).grid(row=row, column=col+1,
                                          sticky=tk.W, pady=8)
            
            # Store reference
            setattr(self, f"aq_{key}", var)
        
        # Air quality status
        self.aq_status_var = tk.StringVar(value="Air Quality: --")
        self.aq_status_label = tk.Label(frame, textvariable=self.aq_status_var,
                                       font=('Arial', 12, 'bold'), bg=self.bg_color)
        self.aq_status_label.grid(row=len(aq_indicators)//2 + 1, column=0,
                                 columnspan=4, pady=20)
    
    def fetch_weather(self):
        """Fetch weather data from API"""
        location = self.location_var.get().strip()
        
        if not location:
            messagebox.showwarning("Input Required", "Please enter a location.")
            return
        
        # Disable button and show progress
        self.fetch_btn.config(state='disabled')
        self.progress.start()
        self.status_var.set("Fetching weather data...")
        
        # Run in separate thread to keep GUI responsive
        thread = threading.Thread(target=self._fetch_weather_thread, args=(location,))
        thread.daemon = True
        thread.start()
    
    def _fetch_weather_thread(self, location):
        """Thread function to fetch weather data"""
        url = f"{self.base_url}?key={self.api_key}&q={location}&aqi=yes"
        
        success = False
        data = None
        
        for attempt in range(1, self.max_retries + 1):
            try:
                self.root.after(0, lambda: self.status_var.set(
                    f"Attempt {attempt}/{self.max_retries}..."))
                
                response = requests.get(url, timeout=10)
                response.raise_for_status()
                
                data = response.json()
                
                # Save to file
                with open(f"{location}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json", "w") as f:
                    json.dump(data, f, indent=4)
                
                success = True
                break
                
            except requests.exceptions.RequestException as e:
                self.root.after(0, lambda msg=str(e): self.status_var.set(f"Error: {msg}"))
                continue
        
        # Update GUI with results
        self.root.after(0, self._update_gui, success, data, location)
    
    def _update_gui(self, success, data, location):
        """Update GUI with fetched data"""
        self.progress.stop()
        self.fetch_btn.config(state='normal')
        
        if success and data:
            self.status_var.set(f"Weather data fetched for {location}")
            
            # Update current weather
            current = data.get('current', {})
            
            # Temperature
            temp_c = current.get('temp_c', '--')
            self.temp_label.config(text=f"{temp_c}°C")
            
            # Condition
            condition = current.get('condition', {}).get('text', '--')
            self.condition_label.config(text=f"Condition: {condition}")
            
            # Update icon (simplified - would use actual icons in production)
            condition_text = condition.lower()
            if 'sun' in condition_text or 'clear' in condition_text:
                self.icon_label.config(text="☀️")
            elif 'rain' in condition_text:
                self.icon_label.config(text="🌧️")
            elif 'cloud' in condition_text:
                self.icon_label.config(text="☁️")
            else:
                self.icon_label.config(text="🌤️")
            
            # Update current weather details
            for attr in ['feelslike_c', 'humidity', 'wind_kph', 'wind_dir',
                        'pressure_mb', 'precip_mm', 'cloud', 'vis_km', 'uv']:
                value = current.get(attr, '--')
                if attr == 'last_updated':
                    value = current.get(attr, '--')
                var = getattr(self, f"current_{attr}")
                var.set(f"{value}" + ("%" if attr == 'humidity' else 
                                     " km/h" if attr == 'wind_kph' else
                                     " mb" if attr == 'pressure_mb' else
                                     " mm" if attr == 'precip_mm' else
                                     " km" if attr == 'vis_km' else ""))
            
            # Update location details
            location_data = data.get('location', {})
            for attr in ['name', 'region', 'country', 'lat', 'lon', 'tz_id', 'localtime']:
                value = location_data.get(attr, '--')
                var = getattr(self, f"location_{attr}")
                var.set(value)
            
            # Update air quality
            aqi = current.get('air_quality', {})
            aq_indicators = ['co', 'o3', 'no2', 'so2', 'pm2_5', 'pm10']
            
            for indicator in aq_indicators:
                value = aqi.get(indicator, '--')
                var = getattr(self, f"aq_{indicator}")
                var.set(f"{value} μg/m³")
            
            # Update AQI indices
            if 'us-epa-index' in aqi:
                var = getattr(self, "aq_us-epa-index")
                var.set(str(aqi['us-epa-index']))
            
            if 'gb-defra-index' in aqi:
                var = getattr(self, "aq_gb-defra-index")
                var.set(str(aqi['gb-defra-index']))
            
            # Update air quality status
            us_aqi = aqi.get('us-epa-index', 0)
            aq_status = self._get_aqi_status(us_aqi)
            self.aq_status_var.set(f"Air Quality: {aq_status}")
            self.aq_status_label.config(
                fg=self._get_aqi_color(us_aqi))
            
            # Show success message
            messagebox.showinfo("Success", f"Weather data for {location} has been loaded successfully!")
            
        else:
            self.status_var.set("Failed to fetch weather data")
            messagebox.showerror("Error", "Could not fetch weather data. Please check the location and try again.")
    
    def _get_aqi_status(self, aqi_value):
        """Convert AQI value to status text"""
        if aqi_value == 1:
            return "Good"
        elif aqi_value == 2:
            return "Moderate"
        elif aqi_value == 3:
            return "Unhealthy for Sensitive Groups"
        elif aqi_value == 4:
            return "Unhealthy"
        elif aqi_value == 5:
            return "Very Unhealthy"
        elif aqi_value == 6:
            return "Hazardous"
        return "Unknown"
    
    def _get_aqi_color(self, aqi_value):
        """Get color based on AQI value"""
        colors = {
            1: '#00e400',  # Green
            2: '#ffff00',  # Yellow
            3: '#ff7e00',  # Orange
            4: '#ff0000',  # Red
            5: '#8f3f97',  # Purple
            6: '#7e0023'   # Maroon
        }
        return colors.get(aqi_value, '#000000')
    
    def clear_data(self):
        """Clear all displayed data"""
        # Clear entry
        self.location_var.set("")
        
        # Reset all labels
        self.temp_label.config(text="--°C")
        self.condition_label.config(text="Condition: --")
        self.icon_label.config(text="🌤️")
        self.status_var.set("Ready")
        self.aq_status_var.set("Air Quality: --")
        self.aq_status_label.config(fg='#000000')
        
        # Reset all StringVars
        for attr in ['feelslike_c', 'humidity', 'wind_kph', 'wind_dir',
                    'pressure_mb', 'precip_mm', 'cloud', 'vis_km', 'uv', 'last_updated']:
            var = getattr(self, f"current_{attr}", None)
            if var:
                var.set("--")
        
        for attr in ['name', 'region', 'country', 'lat', 'lon', 'tz_id', 'localtime']:
            var = getattr(self, f"location_{attr}", None)
            if var:
                var.set("--")
        
        for attr in ['co', 'o3', 'no2', 'so2', 'pm2_5', 'pm10', 'us-epa-index', 'gb-defra-index']:
            var = getattr(self, f"aq_{attr}", None)
            if var:
                var.set("--")

def main():
    root = tk.Tk()
    app = WeatherApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()