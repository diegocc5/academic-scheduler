from dataclasses import dataclass, field
from typing import List, Tuple, Dict

@dataclass
class Group:
    """Represents a unique university practical session group."""
    group_id: str
    course_id: str
    schedule: List[Tuple[str, float, float]]  # [(day, start_hour, end_hour)]
    theory_schedule: List[Tuple[str, float, float]]
    capacity: int
    location: str
    curso: int
    cuatrimestre: int
    enrolled_students: List[str] = field(default_factory=list)

    def has_capacity(self) -> bool:
        """Returns True if the group hasn't reached its maximum student capacity."""
        return len(self.enrolled_students) < self.capacity

    def check_overlap(self, other_group: 'Group') -> bool:
        """
        Hard constraint check: Returns True if this group overlaps in schedule
        with another group from the same semester.
        """
        if self.cuatrimestre != other_group.cuatrimestre:
            return False
            
        for day1, start1, end1 in self.schedule:
            for day2, start2, end2 in other_group.schedule:
                if day1 == day2:
                    if max(start1, start2) < min(end1, end2):
                        return True
        return False
        
    def check_theory_overlap(self) -> float:
        """
        Soft constraint check: Returns the number of minutes this group's practices
        overlap with its OWN theory master classes.
        """
        overlap_minutes = 0.0
        for p_day, p_start, p_end in self.schedule:
            for t_day, t_start, t_end in self.theory_schedule:
                if p_day == t_day:
                    overlap_start = max(p_start, t_start)
                    overlap_end = min(p_end, t_end)
                    if overlap_start < overlap_end:
                        overlap_minutes += (overlap_end - overlap_start) * 60
        return overlap_minutes


@dataclass
class Student:
    """Represents a student enrolled in multiple courses."""
    student_id: str
    enrolled_courses: List[str]
    preferences: Dict[str, str]  # {course_id: preferred_location}
    assigned_groups: List[Group] = field(default_factory=list)

    def get_preference_score(self, course_id: str, group: Group) -> float:
        """
        Calculates a compatibility score for assigning a specific group to this student.
        High scores = Ideal Match. Low scores = Penalty (wrong location, theory overlaps).
        """
        score = 100.0 
        
        preferred_location = self.preferences.get(course_id)
        if preferred_location and preferred_location.lower() in group.location.lower():
            score += 50.0 
        else:
            score -= 50.0 
            
        theory_overlap_mins = group.check_theory_overlap()
        score -= theory_overlap_mins
            
        return score
