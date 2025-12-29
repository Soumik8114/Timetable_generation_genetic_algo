"""
Translation of the Java genetic algorithm to Python
Translates: SchedulerMain.java, Chromosome.java, Gene.java, TimeTable.java
"""

import random
import copy
from typing import List, Dict, Optional, Tuple


class Slot:
    """Translates Slot.java"""
    def __init__(self, student_group: str, teacher_id: int, subject: str):
        self.student_group = student_group
        self.teacher_id = teacher_id
        self.subject = subject
    
    def __repr__(self):
        return f"Slot({self.subject}, Teacher#{self.teacher_id})"


class Gene:
    """Translates Gene.java"""
    def __init__(self, group_index: int, days: int, hours: int):
        self.days = days
        self.hours = hours
        total_slots = days * hours
        
        # Generate random permutation of slot numbers
        self.slotno = list(range(group_index * total_slots, (group_index + 1) * total_slots))
        random. shuffle(self.slotno)
    
    def deep_clone(self):
        return copy.deepcopy(self)


class Chromosome:
    """Translates Chromosome.java"""
    def __init__(self, num_student_groups: int, days: int, hours: int, slots: List[Optional[Slot]]):
        self.days = days
        self.hours = hours
        self.num_student_groups = num_student_groups
        self.slots = slots
        self.genes = [Gene(i, days, hours) for i in range(num_student_groups)]
        self.fitness = self.calculate_fitness()
    
    def calculate_fitness(self) -> float:
        """Translates getFitness() method"""
        conflicts = 0
        total_slots = self.hours * self.days
        
        for slot_time in range(total_slots):
            teacher_list = []
            
            for group_idx in range(self.num_student_groups):
                slot_no = self.genes[group_idx].slotno[slot_time]
                slot = self.slots[slot_no] if slot_no < len(self.slots) else None
                
                if slot is not None:
                    if slot.teacher_id in teacher_list:
                        conflicts += 1
                    else:
                        teacher_list. append(slot.teacher_id)
        
        # Calculate fitness (1 = perfect, 0 = worst)
        if self.num_student_groups > 1:
            fitness = 1 - (conflicts / ((self.num_student_groups - 1) * self.hours * self.days))
        else:
            fitness = 1.0
        
        return max(0.0, min(1.0, fitness))
    
    def deep_clone(self):
        return copy.deepcopy(self)
    
    def __lt__(self, other):
        return self.fitness > other.fitness  # Higher fitness is better


class TimeTableScheduler:
    """Translates SchedulerMain.java"""
    
    def __init__(self, student_groups: List[Dict], teachers: List[Dict], 
                 days_per_week: int = 5, hours_per_day: int = 6,
                 population_size: int = 1000, max_generations: int = 100,
                 crossover_rate: float = 1.0, mutation_rate: float = 0.1):
        
        self.student_groups = student_groups
        self.teachers = teachers
        self.days_per_week = days_per_week
        self.hours_per_day = hours_per_day
        self.population_size = population_size
        self.max_generations = max_generations
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        
        # Generate slots
        self.slots = self._generate_slots()
        
        # Initialize population
        self.population = []
        self.best_chromosome = None
    
    def _assign_teachers(self):
        """Translates assignTeacher() method"""
        for group in self.student_groups:
            group['teacher_ids'] = []
            
            for subject in group['subjects']:
                suitable_teachers = [
                    t for t in self.teachers 
                    if subject in t.get('subjects', [t. get('subject', '')])
                ]
                
                if suitable_teachers:
                    # Find teacher with least assignments
                    teacher = min(suitable_teachers, key=lambda t: t.get('assigned', 0))
                    teacher['assigned'] = teacher.get('assigned', 0) + 1
                    group['teacher_ids'].append(teacher['id'])
                else:
                    group['teacher_ids'].append(-1)  # No teacher available
    
    def _generate_slots(self) -> List[Optional[Slot]]:
        """Translates TimeTable.java"""
        self._assign_teachers()
        
        slots = []
        total_slots_per_group = self.days_per_week * self.hours_per_day
        
        for group_idx, group in enumerate(self.student_groups):
            subject_idx = 0
            hour_count = 1
            
            for slot_idx in range(total_slots_per_group):
                if subject_idx >= len(group['subjects']):
                    # Free period
                    slots.append(None)
                else:
                    subject = group['subjects'][subject_idx]
                    teacher_id = group['teacher_ids'][subject_idx]
                    hours_needed = group['hours'][subject_idx]
                    
                    slot = Slot(group['name'], teacher_id, subject)
                    slots.append(slot)
                    
                    if hour_count < hours_needed:
                        hour_count += 1
                    else:
                        hour_count = 1
                        subject_idx += 1
        
        return slots
    
    def _initialize_population(self):
        """Create initial population"""
        self.population = [
            Chromosome(len(self.student_groups), self.days_per_week, 
                      self.hours_per_day, self.slots)
            for _ in range(self. population_size)
        ]
        self.population.sort()
    
    def _select_parent_roulette(self) -> Chromosome:
        """Translates selectParentRoulette()"""
        # Select from best 10%
        elite_size = self.population_size // 10
        elite = self.population[:elite_size]
        
        fitness_sum = sum(c.fitness for c in elite)
        
        if fitness_sum == 0:
            return random.choice(elite). deep_clone()
        
        pick = random.uniform(0, fitness_sum)
        current_sum = 0
        
        for chromosome in elite:
            current_sum += chromosome.fitness
            if current_sum >= pick:
                return chromosome.deep_clone()
        
        return elite[-1].deep_clone()
    
    def _crossover(self, father: Chromosome, mother: Chromosome) -> Chromosome:
        """Translates crossover() - Two point crossover"""
        child = father.deep_clone()
        random_gene = random.randint(0, len(self.student_groups) - 1)
        
        # Swap one gene between parents
        child.genes[random_gene] = mother.genes[random_gene]. deep_clone()
        child.fitness = child.calculate_fitness()
        
        return child
    
    def _custom_mutation(self, chromosome: Chromosome):
        """Translates customMutation()"""
        old_fitness = chromosome.fitness
        gene_idx = random.randint(0, len(self.student_groups) - 1)
        
        attempts = 0
        max_attempts = 50000
        
        while attempts < max_attempts:
            # Create new random gene
            new_gene = Gene(gene_idx, self.days_per_week, self.hours_per_day)
            chromosome.genes[gene_idx] = new_gene
            new_fitness = chromosome.calculate_fitness()
            
            if new_fitness >= old_fitness:
                chromosome.fitness = new_fitness
                break
            
            attempts += 1
    
    def generate(self) -> Tuple[Optional[Chromosome], int]:
        """Main generation method - translates createNewGenerations()"""
        self._initialize_population()
        
        for generation in range(self.max_generations):
            new_population = []
            
            # Elitism - keep best 10%
            elite_size = self.population_size // 10
            new_population.extend([c. deep_clone() for c in self.population[:elite_size]])
            
            # Generate rest through crossover and mutation
            while len(new_population) < self.population_size:
                father = self._select_parent_roulette()
                mother = self._select_parent_roulette()
                
                # Crossover
                if random.random() < self.crossover_rate:
                    child = self._crossover(father, mother)
                else:
                    child = father.deep_clone()
                
                # Mutation
                self._custom_mutation(child)
                
                # Check if perfect solution found
                if child.fitness >= 1.0:
                    self.best_chromosome = child
                    return child, generation + 1
                
                new_population.append(child)
            
            self.population = new_population
            self.population.sort()
            
            print(f"Generation {generation + 1}: Best Fitness = {self.population[0].fitness:.4f}")
        
        # Return best found
        self.best_chromosome = self.population[0]
        return self. best_chromosome, self.max_generations
    
    def format_timetable(self, chromosome: Chromosome) -> Dict:
        """Convert chromosome to readable timetable format"""
        timetable = {}
        
        for group_idx, group in enumerate(self. student_groups):
            schedule = []
            gene = chromosome.genes[group_idx]
            
            for time_idx in range(self.days_per_week * self.hours_per_day):
                slot_no = gene.slotno[time_idx]
                slot = self.slots[slot_no] if slot_no < len(self.slots) else None
                
                day = time_idx // self.hours_per_day + 1
                hour = time_idx % self.hours_per_day + 1
                
                if slot is not None:
                    teacher_name = next(
                        (t['name'] for t in self.teachers if t['id'] == slot.teacher_id),
                        "Unknown"
                    )
                    
                    schedule.append({
                        'day': day,
                        'hour': hour,
                        'subject': slot.subject,
                        'teacher': teacher_name
                    })
                else:
                    schedule.append({
                        'day': day,
                        'hour': hour,
                        'subject': 'FREE',
                        'teacher': None
                    })
            
            timetable[group['name']] = schedule
        
        return timetable