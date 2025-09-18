#!/usr/bin/env python3
"""
Climate Data Generator and SQL Query Engine
Demonstrates SQL skills with realistic climate data simulation
"""

import sqlite3
import random
import json
from datetime import datetime, timedelta
from pathlib import Path
import sys

class ClimateDataGenerator:
    """Generate and manage climate data for SQL demonstration"""
    
    def __init__(self, db_path="climate_data.db"):
        self.db_path = db_path
        self.conn = None
        self.continents = {
            'North America': ['New York', 'Toronto', 'Mexico City', 'Chicago', 'Vancouver'],
            'South America': ['São Paulo', 'Buenos Aires', 'Lima', 'Bogotá', 'Santiago'],
            'Europe': ['London', 'Paris', 'Berlin', 'Madrid', 'Rome'],
            'Asia': ['Tokyo', 'Mumbai', 'Shanghai', 'Bangkok', 'Seoul'],
            'Africa': ['Lagos', 'Cairo', 'Johannesburg', 'Nairobi', 'Casablanca'],
            'Oceania': ['Sydney', 'Melbourne', 'Auckland', 'Perth', 'Brisbane']
        }
        
        # Realistic rainfall patterns by continent (mm per month)
        self.rainfall_patterns = {
            'North America': [45, 38, 52, 68, 85, 95, 88, 82, 75, 58, 48, 42],
            'South America': [180, 165, 145, 85, 45, 25, 15, 18, 35, 75, 125, 165],
            'Europe': [55, 48, 52, 45, 58, 65, 72, 78, 68, 62, 58, 52],
            'Asia': [25, 32, 48, 85, 125, 185, 225, 198, 145, 85, 45, 28],
            'Africa': [125, 118, 95, 45, 15, 5, 2, 3, 8, 25, 65, 105],
            'Oceania': [95, 88, 78, 52, 35, 28, 25, 28, 42, 58, 75, 85]
        }

    def connect_db(self):
        """Create database connection"""
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.execute("PRAGMA foreign_keys = ON")
            print(f"✅ Connected to database: {self.db_path}")
            return True
        except sqlite3.Error as e:
            print(f"❌ Database connection failed: {e}")
            return False

    def create_schema(self):
        """Create normalized database schema"""
        schema_queries = [
            # Cities table with continent information
            """
            CREATE TABLE IF NOT EXISTS cities (
                city_id INTEGER PRIMARY KEY AUTOINCREMENT,
                city_name VARCHAR(100) NOT NULL,
                continent_name VARCHAR(50) NOT NULL,
                latitude DECIMAL(10, 8),
                longitude DECIMAL(11, 8),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(city_name, continent_name)
            )
            """,
            
            # Rainfall data table
            """
            CREATE TABLE IF NOT EXISTS rainfall_data (
                record_id INTEGER PRIMARY KEY AUTOINCREMENT,
                city_id INTEGER NOT NULL,
                date DATE NOT NULL,
                rainfall_mm DECIMAL(8, 2) NOT NULL CHECK(rainfall_mm >= 0),
                temperature_c DECIMAL(5, 2),
                humidity_percent INTEGER CHECK(humidity_percent BETWEEN 0 AND 100),
                recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (city_id) REFERENCES cities(city_id) ON DELETE CASCADE,
                UNIQUE(city_id, date)
            )
            """,
            
            # Climate summary view for easy querying
            """
            CREATE VIEW IF NOT EXISTS climate_summary AS
            SELECT 
                c.continent_name,
                c.city_name,
                r.date,
                strftime('%Y', r.date) as year,
                strftime('%m', r.date) as month,
                r.rainfall_mm,
                r.temperature_c,
                r.humidity_percent
            FROM rainfall_data r
            JOIN cities c ON r.city_id = c.city_id
            """,
            
            # Indexes for better query performance
            "CREATE INDEX IF NOT EXISTS idx_rainfall_date ON rainfall_data(date)",
            "CREATE INDEX IF NOT EXISTS idx_rainfall_city_date ON rainfall_data(city_id, date)",
            "CREATE INDEX IF NOT EXISTS idx_cities_continent ON cities(continent_name)"
        ]
        
        try:
            for query in schema_queries:
                self.conn.execute(query)
            self.conn.commit()
            print("✅ Database schema created successfully")
            return True
        except sqlite3.Error as e:
            print(f"❌ Schema creation failed: {e}")
            return False

    def populate_cities(self):
        """Insert city data"""
        cities_data = []
        for continent, cities in self.continents.items():
            for city in cities:
                # Generate realistic coordinates
                lat = random.uniform(-60, 70)
                lng = random.uniform(-180, 180)
                cities_data.append((city, continent, lat, lng))
        
        try:
            self.conn.executemany(
                "INSERT OR IGNORE INTO cities (city_name, continent_name, latitude, longitude) VALUES (?, ?, ?, ?)",
                cities_data
            )
            self.conn.commit()
            print(f"✅ Inserted {len(cities_data)} cities")
            return True
        except sqlite3.Error as e:
            print(f"❌ City insertion failed: {e}")
            return False

    def generate_rainfall_data(self, start_year=2000, end_year=2023):
        """Generate realistic rainfall data"""
        print(f"🌧️ Generating rainfall data from {start_year} to {end_year}...")
        
        # Get city IDs
        cities_query = "SELECT city_id, city_name, continent_name FROM cities"
        cities = self.conn.execute(cities_query).fetchall()
        
        rainfall_records = []
        total_records = 0
        
        for city_id, city_name, continent in cities:
            base_pattern = self.rainfall_patterns[continent]
            
            for year in range(start_year, end_year + 1):
                for month in range(1, 13):
                    # Calculate days in month
                    if month == 2:
                        days = 29 if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0) else 28
                    elif month in [4, 6, 9, 11]:
                        days = 30
                    else:
                        days = 31
                    
                    # Generate realistic daily rainfall
                    base_monthly = base_pattern[month - 1]
                    
                    for day in range(1, days + 1):
                        date = f"{year}-{month:02d}-{day:02d}"
                        
                        # Add realistic variation
                        daily_rainfall = max(0, random.normalvariate(
                            base_monthly / days,
                            base_monthly / days * 0.3
                        ))
                        
                        # Add climate change trend (slight increase over time)
                        trend_factor = 1 + (year - 2000) * 0.002
                        daily_rainfall *= trend_factor
                        
                        # Add seasonal extremes occasionally
                        if random.random() < 0.05:  # 5% chance of extreme weather
                            daily_rainfall *= random.uniform(2, 5)
                        
                        # Generate correlated temperature and humidity
                        base_temp = 20 + 10 * abs(random.normalvariate(0, 1))
                        if daily_rainfall > base_monthly / days * 2:
                            base_temp -= random.uniform(2, 5)  # Rain cools temperature
                        
                        humidity = min(100, max(30, 
                            70 + daily_rainfall * 2 + random.uniform(-10, 10)
                        ))
                        
                        rainfall_records.append((
                            city_id, date, round(daily_rainfall, 2),
                            round(base_temp, 1), int(humidity)
                        ))
                        total_records += 1
                
                if year % 5 == 0:
                    print(f"  📅 Completed year {year} for {city_name}")
        
        # Insert in batches for better performance
        batch_size = 10000
        try:
            for i in range(0, len(rainfall_records), batch_size):
                batch = rainfall_records[i:i + batch_size]
                self.conn.executemany(
                    """INSERT OR IGNORE INTO rainfall_data 
                       (city_id, date, rainfall_mm, temperature_c, humidity_percent) 
                       VALUES (?, ?, ?, ?, ?)""",
                    batch
                )
                print(f"  💾 Inserted batch {i//batch_size + 1}/{(len(rainfall_records)-1)//batch_size + 1}")
            
            self.conn.commit()
            print(f"✅ Generated {total_records:,} rainfall records")
            return True
        except sqlite3.Error as e:
            print(f"❌ Rainfall data generation failed: {e}")
            return False

    def run_demo_queries(self):
        """Execute demonstration SQL queries"""
        demo_queries = {
            "Monthly Averages": """
                -- Calculate average monthly rainfall by continent
                SELECT 
                    c.continent_name,
                    strftime('%m', r.date) as month,
                    ROUND(AVG(r.rainfall_mm), 2) as avg_rainfall,
                    COUNT(*) as data_points
                FROM rainfall_data r
                JOIN cities c ON r.city_id = c.city_id
                WHERE r.date BETWEEN '2020-01-01' AND '2023-12-31'
                GROUP BY c.continent_name, month
                ORDER BY c.continent_name, month;
            """,
            
            "Global Distribution": """
                -- Calculate percentage of global rainfall by continent for 2023
                WITH continent_totals AS (
                    SELECT 
                        c.continent_name,
                        SUM(r.rainfall_mm) as total_rainfall
                    FROM rainfall_data r
                    JOIN cities c ON r.city_id = c.city_id
                    WHERE strftime('%Y', r.date) = '2023'
                    GROUP BY c.continent_name
                ),
                global_total AS (
                    SELECT SUM(total_rainfall) as global_rainfall
                    FROM continent_totals
                )
                SELECT 
                    ct.continent_name,
                    ct.total_rainfall,
                    ROUND((ct.total_rainfall * 100.0 / gt.global_rainfall), 2) as percentage
                FROM continent_totals ct
                CROSS JOIN global_total gt
                ORDER BY ct.total_rainfall DESC;
            """,
            
            "Trend Analysis": """
                -- Analyze yearly rainfall trends with moving averages
                WITH yearly_data AS (
                    SELECT 
                        strftime('%Y', r.date) as year,
                        c.continent_name,
                        SUM(r.rainfall_mm) as annual_rainfall
                    FROM rainfall_data r
                    JOIN cities c ON r.city_id = c.city_id
                    GROUP BY year, c.continent_name
                )
                SELECT 
                    year,
                    continent_name,
                    annual_rainfall,
                    AVG(annual_rainfall) OVER (
                        PARTITION BY continent_name 
                        ORDER BY year 
                        ROWS BETWEEN 2 PRECEDING AND 2 FOLLOWING
                    ) as moving_avg,
                    ROUND(
                        ((annual_rainfall - LAG(annual_rainfall, 1) OVER (
                            PARTITION BY continent_name 
                            ORDER BY year
                        )) * 100.0 / LAG(annual_rainfall, 1) OVER (
                            PARTITION BY continent_name 
                            ORDER BY year
                        )), 2
                    ) as year_over_year_change
                FROM yearly_data
                WHERE year >= '2010'
                ORDER BY continent_name, year;
            """
        }
        
        print("\n🔍 Running demonstration queries...\n")
        
        for query_name, query in demo_queries.items():
            print(f"📊 {query_name}")
            print("=" * 50)
            try:
                cursor = self.conn.execute(query)
                results = cursor.fetchall()
                headers = [description[0] for description in cursor.description]
                
                # Print headers
                print(" | ".join(f"{h:>15}" for h in headers))
                print("-" * (len(headers) * 18))
                
                # Print first 10 rows
                for i, row in enumerate(results[:10]):
                    print(" | ".join(f"{str(val):>15}" for val in row))
                
                if len(results) > 10:
                    print(f"... and {len(results) - 10} more rows")
                
                print(f"Total rows: {len(results)}")
                print("\n")
                
            except sqlite3.Error as e:
                print(f"❌ Query failed: {e}\n")

    def export_sample_data(self, output_file="sample_data.json"):
        """Export sample data for web frontend"""
        queries = {
            'monthly_rainfall': """
                SELECT 
                    c.continent_name,
                    strftime('%m', r.date) as month,
                    ROUND(AVG(r.rainfall_mm), 2) as avg_rainfall
                FROM rainfall_data r
                JOIN cities c ON r.city_id = c.city_id
                WHERE r.date BETWEEN '2020-01-01' AND '2023-12-31'
                GROUP BY c.continent_name, month
                ORDER BY c.continent_name, month
            """,
            
            'yearly_distribution': """
                WITH continent_totals AS (
                    SELECT 
                        strftime('%Y', r.date) as year,
                        c.continent_name,
                        SUM(r.rainfall_mm) as total_rainfall
                    FROM rainfall_data r
                    JOIN cities c ON r.city_id = c.city_id
                    WHERE strftime('%Y', r.date) BETWEEN '2019' AND '2023'
                    GROUP BY year, c.continent_name
                ),
                yearly_global AS (
                    SELECT 
                        year,
                        SUM(total_rainfall) as global_rainfall
                    FROM continent_totals
                    GROUP BY year
                )
                SELECT 
                    ct.year,
                    ct.continent_name,
                    ROUND((ct.total_rainfall * 100.0 / yg.global_rainfall), 0) as percentage
                FROM continent_totals ct
                JOIN yearly_global yg ON ct.year = yg.year
                ORDER BY ct.year, ct.total_rainfall DESC
            """
        }
        
        sample_data = {}
        
        for data_type, query in queries.items():
            try:
                results = self.conn.execute(query).fetchall()
                sample_data[data_type] = results
                print(f"✅ Exported {len(results)} records for {data_type}")
            except sqlite3.Error as e:
                print(f"❌ Export failed for {data_type}: {e}")
        
        # Save to JSON file
        try:
            with open(output_file, 'w') as f:
                json.dump(sample_data, f, indent=2, default=str)
            print(f"✅ Sample data exported to {output_file}")
        except IOError as e:
            print(f"❌ File write failed: {e}")

    def get_database_stats(self):
        """Get database statistics"""
        stats_queries = {
            'Total Cities': "SELECT COUNT(*) FROM cities",
            'Total Records': "SELECT COUNT(*) FROM rainfall_data",
            'Date Range': "SELECT MIN(date), MAX(date) FROM rainfall_data",
            'Continents': "SELECT COUNT(DISTINCT continent_name) FROM cities",
            'Avg Daily Rainfall': "SELECT ROUND(AVG(rainfall_mm), 2) FROM rainfall_data"
        }
        
        print("\n📈 Database Statistics")
        print("=" * 30)
        
        for stat_name, query in stats_queries.items():
            try:
                result = self.conn.execute(query).fetchone()
                if len(result) == 1:
                    print(f"{stat_name}: {result[0]}")
                else:
                    print(f"{stat_name}: {' to '.join(map(str, result))}")
            except sqlite3.Error as e:
                print(f"{stat_name}: Error - {e}")

    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            print("🔒 Database connection closed")

def main():
    """Main execution function"""
    print("🌍 Climate Data SQL Showcase Generator")
    print("=" * 50)
    
    # Create data directory
    Path("data").mkdir(exist_ok=True)
    
    # Initialize generator
    generator = ClimateDataGenerator("data/climate_data.db")
    
    if not generator.connect_db():
        sys.exit(1)
    
    try:
        # Setup database
        if generator.create_schema():
            print("📋 Schema created")
        
        if generator.populate_cities():
            print("🏙️ Cities populated")
        
        if generator.generate_rainfall_data():
            print("🌧️ Rainfall data generated")
        
        # Run demonstrations
        generator.run_demo_queries()
        generator.get_database_stats()
        generator.export_sample_data("data/sample_data.json")
        
        print("\n🎉 SQL Climate Dashboard data generation complete!")
        print("You can now use this database to demonstrate SQL skills.")
        
    except KeyboardInterrupt:
        print("\n⚠️ Operation cancelled by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
    finally:
        generator.close()

if __name__ == "__main__":
    main()