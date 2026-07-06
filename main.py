from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from datetime import datetime

app = FastAPI()

courses_db = [
    {"id": 1, "course_name": "FastAPI Masterclass", "duration_hours": 32, "price": 1500000, "status": "active", "created_at": "2026-07-01T02:00:00Z"},
    {"id": 2, "course_name": "NextJS Next-Level", "duration_hours": 45, "price": 1800000, "status": "active", "created_at": "2026-07-01T03:15:00Z"}
]

class CourSchema(BaseModel):
    courses_name : str = Field(..., min_length= 5)
    duration_hours : int = Field(..., gt= 0)
    price: int = Field(..., gt= 0)

def response_template(status_code: int, message: str, data, error, path: str):
    return{"statusCode": status_code, "message": message, "data": data,
            "error": error, "timestamp": datetime.utcnow().isoformat() + "Z", "path": path}

@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException):

    return JSONResponse(
         status_code=exc.status_code,
        content=response_template(
            exc.status_code,
            exc.detail["message"],
            None,
            exc.detail["error"],
            request.url.path
        )
    )

@app.exception_handler(RequestValidationError)
def validation_exception_handler(request: Request, exc: RequestValidationError):

    return JSONResponse(
        status_code= 422,
        content= response_template(
            422,
            "Dữ liệu gửi lên không hợp lệ!",
            None,
            exc.errors(),
            request.url.path
        )
    )

@app.get("/courses")
def get_courses(request: Request):

    return response_template(
        200,
        "Lấy danh sách khóa học thành công",
        courses_db,
        None,
        request.url.path
    )

@app.post("/courses", status_code= 201)
def Create_new_course(course: CourSchema, request: Request):
    course_id = len(courses_db) + 1

    for item in courses_db:
        if item["course_name"].lower() == course.courses_name.lower():

            raise HTTPException(
                status_code= 400,
                detail={"message": "Lỗi: Tên khóa học này đã tồn tại trong danh mục đào tạo!",
                        "error": "ERR-EDU-01: Course name duplicates an existing record in memory array."}
            )

    new_course = {
        "id": course_id,
        "course_name": course.courses_name,
        "duration_hours": course.duration_hours,
        "price": course.price,
        "status": "active",
        "created_at": datetime.utcnow().isoformat() + "Z"
    }

    courses_db.append(new_course)

    return response_template(
        201,
        "Tạo mới khóa học thành công !",
        new_course,
        None,
        request.url.path 
    )

@app.delete("/courses/{course_id}")
def delete_course(course_id: int, request: Request):

    for course in courses_db:
        if course["id"] == course_id:
            courses_db.remove(course)
            return response_template(
                200,
                "Xóa khóa học thành công!",
                None,
                None,
                request.url.path
            )

    raise HTTPException(
        status_code=404,
        detail={
            "message": "Lỗi: Không tìm thấy mã khóa học yêu cầu để xóa!",
            "error": "ERR-EDU-02: Target course ID can not be found."}
    )