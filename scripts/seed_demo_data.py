import sys
from pathlib import Path

from sqlalchemy import text

sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.core.security import get_password_hash
from app.database import SessionLocal


def first(db, sql, params=None):
    return db.execute(text(sql), params or {}).first()


def scalar(db, sql, params=None):
    return db.execute(text(sql), params or {}).scalar_one()


def ensure_demo_data():
    with SessionLocal() as db:
        roles = {}
        for role_name, desc in [
            ("Admin", "Full system control"),
            ("Teacher", "Teacher module access"),
            ("Student", "Student portal access"),
            ("Parent", "Parent portal access"),
        ]:
            row = first(db, "SELECT TOP 1 RoleId FROM Roles WHERE RoleName=:name", {"name": role_name})
            roles[role_name] = row.RoleId if row else scalar(
                db,
                "INSERT INTO Roles (RoleName, Description, IsActive) OUTPUT INSERTED.RoleId VALUES (:name,:desc,1)",
                {"name": role_name, "desc": desc},
            )

        user_specs = [
            ("System Administrator", "admin@ums.local", "01700000001", "Admin@12345", "Admin"),
            ("Demo Teacher", "teacher@ums.local", "01700000002", "Teacher@12345", "Teacher"),
            ("Demo Student", "student@ums.local", "01700000003", "Student@12345", "Student"),
            ("Demo Parent", "parent@ums.local", "01700000004", "Parent@12345", "Parent"),
        ]
        users = {}
        for full_name, email, phone, password, role in user_specs:
            row = first(db, "SELECT TOP 1 UserId FROM Users WHERE Email=:email OR Phone=:phone", {"email": email, "phone": phone})
            if row:
                user_id = row.UserId
                db.execute(
                    text("UPDATE Users SET FullName=:full_name, Email=:email, Phone=:phone, IsActive=1, UpdatedAt=SYSDATETIME() WHERE UserId=:user_id"),
                    {"full_name": full_name, "email": email, "phone": phone, "user_id": user_id},
                )
            else:
                user_id = scalar(
                    db,
                    "INSERT INTO Users (FullName, Email, Phone, PasswordHash, IsActive) OUTPUT INSERTED.UserId VALUES (:full_name,:email,:phone,:hash,1)",
                    {"full_name": full_name, "email": email, "phone": phone, "hash": get_password_hash(password)},
                )
            users[role] = user_id
            if not first(db, "SELECT TOP 1 UserRoleId FROM UserRoles WHERE UserId=:user_id AND RoleId=:role_id", {"user_id": user_id, "role_id": roles[role]}):
                db.execute(text("INSERT INTO UserRoles (UserId, RoleId) VALUES (:user_id,:role_id)"), {"user_id": user_id, "role_id": roles[role]})

        dep = first(db, "SELECT TOP 1 DepartmentId FROM Departments WHERE DepartmentCode='CSE'")
        dep_id = dep.DepartmentId if dep else scalar(db, "INSERT INTO Departments (DepartmentCode,DepartmentName,IsActive) OUTPUT INSERTED.DepartmentId VALUES ('CSE','Computer Science and Engineering',1)")

        prog = first(db, "SELECT TOP 1 ProgramId FROM Programs WHERE ProgramCode='BSC-CSE'")
        prog_id = prog.ProgramId if prog else scalar(
            db,
            "INSERT INTO Programs (DepartmentId,ProgramCode,ProgramName,DurationSemester,IsActive) OUTPUT INSERTED.ProgramId VALUES (:dep,'BSC-CSE','BSc in Computer Science and Engineering',8,1)",
            {"dep": dep_id},
        )

        sem = first(db, "SELECT TOP 1 SemesterId FROM Semesters WHERE ProgramId=:prog AND SemesterNo=1", {"prog": prog_id})
        sem_id = sem.SemesterId if sem else scalar(
            db,
            "INSERT INTO Semesters (ProgramId,SemesterName,SemesterNo,StartDate,EndDate,IsActive) OUTPUT INSERTED.SemesterId VALUES (:prog,'Semester 1',1,'2026-01-01','2026-06-30',1)",
            {"prog": prog_id},
        )

        course = first(db, "SELECT TOP 1 CourseId FROM Courses WHERE CourseCode='CSE101'")
        course_id = course.CourseId if course else scalar(
            db,
            "INSERT INTO Courses (DepartmentId,ProgramId,SemesterId,CourseCode,CourseTitle,Credit,CourseType,IsActive) OUTPUT INSERTED.CourseId VALUES (:dep,:prog,:sem,'CSE101','Introduction to Programming',3.00,'Theory',1)",
            {"dep": dep_id, "prog": prog_id, "sem": sem_id},
        )

        section = first(db, "SELECT TOP 1 ClassSectionId FROM ClassSections WHERE ProgramId=:prog AND SemesterId=:sem AND SectionName='A'", {"prog": prog_id, "sem": sem_id})
        section_id = section.ClassSectionId if section else scalar(
            db,
            "INSERT INTO ClassSections (ProgramId,SemesterId,SectionName,BatchName,IsActive) OUTPUT INSERTED.ClassSectionId VALUES (:prog,:sem,'A','2026',1)",
            {"prog": prog_id, "sem": sem_id},
        )

        teacher = first(db, "SELECT TOP 1 TeacherId FROM Teachers WHERE UserId=:user_id", {"user_id": users["Teacher"]})
        teacher_id = teacher.TeacherId if teacher else scalar(
            db,
            "INSERT INTO Teachers (UserId,TeacherCode,DepartmentId,Designation,JoiningDate,Status) OUTPUT INSERTED.TeacherId VALUES (:user_id,'T-1001',:dep,'Lecturer','2026-01-01','Active')",
            {"user_id": users["Teacher"], "dep": dep_id},
        )

        student = first(db, "SELECT TOP 1 StudentId FROM Students WHERE UserId=:user_id", {"user_id": users["Student"]})
        student_id = student.StudentId if student else scalar(
            db,
            "INSERT INTO Students (UserId,StudentCode,ProgramId,CurrentSemesterId,AdmissionDate,AcademicHistory,Status) OUTPUT INSERTED.StudentId VALUES (:user_id,'S-1001',:prog,:sem,'2026-01-01','HSC','Active')",
            {"user_id": users["Student"], "prog": prog_id, "sem": sem_id},
        )

        parent = first(db, "SELECT TOP 1 ParentId FROM Parents WHERE UserId=:user_id", {"user_id": users["Parent"]})
        parent_id = parent.ParentId if parent else scalar(db, "INSERT INTO Parents (UserId,Occupation,RelationshipType) OUTPUT INSERTED.ParentId VALUES (:user_id,'Service','Guardian')", {"user_id": users["Parent"]})
        if not first(db, "SELECT TOP 1 ParentStudentId FROM ParentStudents WHERE ParentId=:parent AND StudentId=:student", {"parent": parent_id, "student": student_id}):
            db.execute(text("INSERT INTO ParentStudents (ParentId,StudentId) VALUES (:parent,:student)"), {"parent": parent_id, "student": student_id})

        if not first(db, "SELECT TOP 1 EnrollmentId FROM StudentEnrollments WHERE StudentId=:student AND CourseId=:course", {"student": student_id, "course": course_id}):
            db.execute(text("INSERT INTO StudentEnrollments (StudentId,CourseId,SemesterId,ClassSectionId,Status) VALUES (:student,:course,:sem,:section,'Enrolled')"), {"student": student_id, "course": course_id, "sem": sem_id, "section": section_id})

        if not first(db, "SELECT TOP 1 AssignmentId FROM TeacherCourseAssignments WHERE TeacherId=:teacher AND CourseId=:course", {"teacher": teacher_id, "course": course_id}):
            db.execute(text("INSERT INTO TeacherCourseAssignments (TeacherId,CourseId,ClassSectionId,SemesterId) VALUES (:teacher,:course,:section,:sem)"), {"teacher": teacher_id, "course": course_id, "section": section_id, "sem": sem_id})

        room = first(db, "SELECT TOP 1 RoomId FROM Rooms WHERE RoomCode='R-101'")
        room_id = room.RoomId if room else scalar(db, "INSERT INTO Rooms (RoomCode,RoomName,Capacity,IsActive) OUTPUT INSERTED.RoomId VALUES ('R-101','Room 101',50,1)")

        sched = first(db, "SELECT TOP 1 ScheduleId FROM ClassSchedules WHERE CourseId=:course AND ClassSectionId=:section", {"course": course_id, "section": section_id})
        sched_id = sched.ScheduleId if sched else scalar(
            db,
            "INSERT INTO ClassSchedules (CourseId,ClassSectionId,TeacherId,RoomId,DayOfWeek,StartTime,EndTime,EffectiveFrom,IsActive) OUTPUT INSERTED.ScheduleId VALUES (:course,:section,:teacher,:room,1,'09:00','10:30','2026-01-01',1)",
            {"course": course_id, "section": section_id, "teacher": teacher_id, "room": room_id},
        )

        sess = first(db, "SELECT TOP 1 AttendanceSessionId FROM AttendanceSessions WHERE CourseId=:course AND ClassSectionId=:section", {"course": course_id, "section": section_id})
        sess_id = sess.AttendanceSessionId if sess else scalar(
            db,
            "INSERT INTO AttendanceSessions (CourseId,ClassSectionId,TeacherId,AttendanceDate,Topic) OUTPUT INSERTED.AttendanceSessionId VALUES (:course,:section,:teacher,'2026-07-11','Introduction')",
            {"course": course_id, "section": section_id, "teacher": teacher_id},
        )

        if not first(db, "SELECT TOP 1 AttendanceRecordId FROM AttendanceRecords WHERE AttendanceSessionId=:sess AND StudentId=:student", {"sess": sess_id, "student": student_id}):
            db.execute(text("INSERT INTO AttendanceRecords (AttendanceSessionId,StudentId,Status,Remarks) VALUES (:sess,:student,'Present','Seed')"), {"sess": sess_id, "student": student_id})

        exam = first(db, "SELECT TOP 1 ExamId FROM Exams WHERE ExamTitle='Midterm Demo Exam'")
        exam_id = exam.ExamId if exam else scalar(
            db,
            "INSERT INTO Exams (CourseId,ClassSectionId,CreatedByTeacherId,ExamTitle,ExamType,StartTime,EndTime,DurationMinutes,TotalMarks,Status,IsPublished) OUTPUT INSERTED.ExamId VALUES (:course,:section,:teacher,'Midterm Demo Exam','Written','2026-07-11T10:00:00','2026-07-11T11:00:00',60,100,'Scheduled',0)",
            {"course": course_id, "section": section_id, "teacher": teacher_id},
        )

        question = first(db, "SELECT TOP 1 QuestionId FROM ExamQuestions WHERE ExamId=:exam", {"exam": exam_id})
        question_id = question.QuestionId if question else scalar(db, "INSERT INTO ExamQuestions (ExamId,QuestionType,QuestionText,Marks,SortOrder,CorrectAnswer) OUTPUT INSERTED.QuestionId VALUES (:exam,'MCQ','What is 2 + 2?',5,1,'4')", {"exam": exam_id})

        option = first(db, "SELECT TOP 1 OptionId FROM ExamOptions WHERE QuestionId=:question", {"question": question_id})
        option_id = option.OptionId if option else scalar(db, "INSERT INTO ExamOptions (QuestionId,OptionText,IsCorrect) OUTPUT INSERTED.OptionId VALUES (:question,'4',1)", {"question": question_id})

        sub = first(db, "SELECT TOP 1 SubmissionId FROM ExamSubmissions WHERE ExamId=:exam AND StudentId=:student", {"exam": exam_id, "student": student_id})
        sub_id = sub.SubmissionId if sub else scalar(
            db,
            "INSERT INTO ExamSubmissions (ExamId,StudentId,StartedAt,SubmittedAt,Status,TotalObtainedMarks) OUTPUT INSERTED.SubmissionId VALUES (:exam,:student,'2026-07-11T10:05:00','2026-07-11T10:45:00','Submitted',5)",
            {"exam": exam_id, "student": student_id},
        )

        if not first(db, "SELECT TOP 1 AnswerId FROM ExamAnswers WHERE SubmissionId=:sub AND QuestionId=:question", {"sub": sub_id, "question": question_id}):
            db.execute(text("INSERT INTO ExamAnswers (SubmissionId,QuestionId,AnswerText,SelectedOptionId,ObtainedMarks,Feedback,GradedByTeacherId,GradedAt) VALUES (:sub,:question,'4',:option,5,'Good',:teacher,'2026-07-11T12:00:00')"), {"sub": sub_id, "question": question_id, "option": option_id, "teacher": teacher_id})

        result = first(db, "SELECT TOP 1 ResultId FROM Results WHERE ExamId=:exam AND StudentId=:student", {"exam": exam_id, "student": student_id})
        result_id = result.ResultId if result else scalar(
            db,
            "INSERT INTO Results (ExamId,StudentId,CourseId,TotalMarks,ObtainedMarks,Grade,GradePoint,Status,SubmittedByTeacherId,SubmittedAt) OUTPUT INSERTED.ResultId VALUES (:exam,:student,:course,100,85,'A',4.00,'Draft',:teacher,'2026-07-11T12:30:00')",
            {"exam": exam_id, "student": student_id, "course": course_id, "teacher": teacher_id},
        )

        if not first(db, "SELECT TOP 1 ApprovalLogId FROM ResultApprovalLogs WHERE ResultId=:result", {"result": result_id}):
            db.execute(text("INSERT INTO ResultApprovalLogs (ResultId,ActionByUserId,ActionType,Remarks) VALUES (:result,:admin,'Submitted','Seed approval log')"), {"result": result_id, "admin": users["Admin"]})

        fee = first(db, "SELECT TOP 1 FeeStructureId FROM FeeStructures WHERE FeeName='Semester Fee'")
        fee_id = fee.FeeStructureId if fee else scalar(db, "INSERT INTO FeeStructures (ProgramId,SemesterId,FeeName,Amount,DueDate,IsActive) OUTPUT INSERTED.FeeStructureId VALUES (:prog,:sem,'Semester Fee',15000,'2026-08-01',1)", {"prog": prog_id, "sem": sem_id})

        sf = first(db, "SELECT TOP 1 StudentFeeId FROM StudentFees WHERE StudentId=:student AND FeeStructureId=:fee", {"student": student_id, "fee": fee_id})
        sf_id = sf.StudentFeeId if sf else scalar(db, "INSERT INTO StudentFees (StudentId,FeeStructureId,TotalAmount,PaidAmount,Status) OUTPUT INSERTED.StudentFeeId VALUES (:student,:fee,15000,5000,'Partial')", {"student": student_id, "fee": fee_id})

        if not first(db, "SELECT TOP 1 PaymentId FROM Payments WHERE StudentFeeId=:sf", {"sf": sf_id}):
            db.execute(text("INSERT INTO Payments (StudentFeeId,StudentId,Amount,PaymentMethod,TransactionNo,ReceivedByUserId,Remarks) VALUES (:sf,:student,5000,'Cash','TXN-SEED-001',:admin,'Seed payment')"), {"sf": sf_id, "student": student_id, "admin": users["Admin"]})

        if not first(db, "SELECT TOP 1 InvoiceId FROM Invoices WHERE StudentFeeId=:sf", {"sf": sf_id}):
            db.execute(text("INSERT INTO Invoices (StudentFeeId,StudentId,InvoiceNo,Amount,Status) VALUES (:sf,:student,'INV-SEED-001',15000,'Generated')"), {"sf": sf_id, "student": student_id})

        if not first(db, "SELECT TOP 1 RequestId FROM ScheduleChangeRequests WHERE ScheduleId=:sched", {"sched": sched_id}):
            db.execute(text("INSERT INTO ScheduleChangeRequests (ScheduleId,RequestedByTeacherId,RequestedRoomId,RequestedDayOfWeek,RequestedStartTime,RequestedEndTime,Reason,Status) VALUES (:sched,:teacher,:room,2,'11:00','12:30','Seed request','Pending')"), {"sched": sched_id, "teacher": teacher_id, "room": room_id})

        if not first(db, "SELECT TOP 1 NotificationId FROM Notifications WHERE Title='Welcome'"):
            db.execute(text("INSERT INTO Notifications (UserId,Title,Message,NotificationType,IsRead) VALUES (:user,'Welcome','Welcome to University Management System','Info',0)"), {"user": users["Admin"]})

        db.commit()
        print("seed complete")


if __name__ == "__main__":
    ensure_demo_data()
