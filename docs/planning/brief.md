```json
{
  "overview": {
    "project_name": "사내 도서 대여 서비스",
    "team_name": "오르빗팀",
    "team_members": [
      "김하나",
      "이두리"
    ],
    "written_on": "2026-12-10",
    "summary": "직원이 회원가입하고 로그인해 사내 책장의 책을 검색하고 빌리고 반납하게 해서, 누가 어떤 책을 가지고 있는지 항상 알 수 있게 한다."
  },
  "user_problem": {
    "target_users": "사내 책장의 책을 빌려 읽는 직원",
    "usage_context": "읽고 싶은 책이 책장에 있는지, 누가 빌려 갔는지 확인할 때",
    "current_method": "책장 옆 종이 장부에 이름과 책 제목을 손으로 적는다.",
    "pain_points": "장부에 적지 않고 가져가거나 남의 이름을 적는 일이 있어, 책이 어디 있는지 알 수 없다.",
    "evidence": [
      "지난 분기 책 120권 중 행방을 모르는 책 9권"
    ]
  },
  "goals": {
    "expected_change": "직원이 자기 계정으로 로그인해 책을 빌리므로, 빌린 사람과 반납 예정일이 정확하게 기록으로 남는다.",
    "metrics": [
      {
        "name": "행방을 모르는 책 수",
        "current_value": "9권",
        "target_value": "0권",
        "measurement_method": "분기 말에 책장의 실제 책과 저장된 대여 기록을 비교한다.",
        "measurement_timing": "출시 3개월 뒤"
      }
    ]
  },
  "release_scope": {
    "features": [
      {
        "id": "FEAT-001",
        "name": "회원가입",
        "behavior_and_value": "아이디, 비밀번호, 이름을 입력하면 계정을 만든다.",
        "priority": "높음",
        "included_in_release": true,
        "done_criteria": [
          "아이디, 비밀번호, 이름을 올바르게 입력하면 계정이 만들어지고 로그인 화면으로 이동한다.",
          "이미 있는 아이디로 가입하면 계정이 만들어지지 않고 \"이미 사용 중인 아이디입니다\"라고 나타난다.",
          "비밀번호가 8자보다 짧으면 계정이 만들어지지 않는다."
        ]
      },
      {
        "id": "FEAT-002",
        "name": "로그인과 로그아웃",
        "behavior_and_value": "아이디와 비밀번호가 맞으면 로그인하고, 로그아웃하면 로그인 화면으로 돌아간다.",
        "priority": "높음",
        "included_in_release": true,
        "done_criteria": [
          "아이디와 비밀번호가 맞으면 도서 목록 화면으로 이동하고 화면 위에 내 이름이 나타난다.",
          "아이디나 비밀번호가 틀리면 \"아이디 또는 비밀번호가 맞지 않습니다\"라고 나타난다.",
          "로그아웃하면 로그인 화면으로 이동하고, 로그인하지 않은 상태로 도서 목록 주소에 들어가면 로그인 화면으로 이동한다."
        ]
      },
      {
        "id": "FEAT-003",
        "name": "도서 목록 보기",
        "behavior_and_value": "등록된 책의 제목, 저자, 대여 상태를 보여 주고, 제목으로 검색한다.",
        "priority": "높음",
        "included_in_release": true,
        "done_criteria": [
          "목록에 등록된 모든 책이 제목, 저자, 대여 상태와 함께 나타난다.",
          "검색어를 입력하면 제목에 그 글자가 들어 있는 책만 나타난다.",
          "검색 결과가 없으면 \"찾는 책이 없습니다\"라고 나타난다."
        ]
      },
      {
        "id": "FEAT-004",
        "name": "도서 등록",
        "behavior_and_value": "제목과 저자를 입력하면 책을 목록에 추가한다.",
        "priority": "중간",
        "included_in_release": true,
        "done_criteria": [
          "제목과 저자를 입력해 등록하면 목록에 '대여 가능' 상태로 나타난다.",
          "제목이 비어 있으면 등록되지 않는다."
        ]
      },
      {
        "id": "FEAT-005",
        "name": "도서 대여",
        "behavior_and_value": "로그인한 직원이 대여 가능한 책의 대여 버튼을 누르면 자기 이름으로 대여 기록을 저장한다.",
        "priority": "높음",
        "included_in_release": true,
        "done_criteria": [
          "대여 가능한 책을 빌리면 상태가 '대여 중'으로 바뀌고 빌린 사람(로그인한 직원의 이름)과 반납 예정일이 나타난다.",
          "반납 예정일은 빌린 날에서 14일 뒤다.",
          "이미 대여 중인 책은 빌릴 수 없다."
        ]
      },
      {
        "id": "FEAT-006",
        "name": "도서 반납",
        "behavior_and_value": "자기가 빌린 책을 반납 처리하면 다시 빌릴 수 있게 된다.",
        "priority": "높음",
        "included_in_release": true,
        "done_criteria": [
          "내가 빌린 책을 반납하면 상태가 '대여 가능'으로 바뀐다.",
          "다른 사람이 빌린 책에는 반납 버튼이 나타나지 않고, 반납 요청을 보내도 처리되지 않는다.",
          "반납한 책은 다른 사람이 다시 빌릴 수 있다."
        ]
      }
    ],
    "out_of_scope": [
      "비밀번호 찾기와 변경",
      "이메일 인증",
      "관리자 권한",
      "예약 대기",
      "연체 알림",
      "책 삭제와 수정"
    ],
    "supported_platforms": [
      "PC 웹 브라우저"
    ],
    "project_type": "웹 서비스",
    "tech_stack": [
      {
        "area": "백엔드",
        "choice": "Python, FastAPI",
        "reason": "팀이 익숙하고 빠르게 만들 수 있다.",
        "origin": "explicit"
      },
      {
        "area": "화면",
        "choice": "React",
        "reason": "로그인 상태와 대여 상태를 새로고침 없이 바꿔 보여 줄 수 있다.",
        "origin": "explicit"
      },
      {
        "area": "데이터베이스",
        "choice": "SQLite",
        "reason": "별도 서버 없이 쓸 수 있다.",
        "origin": "explicit"
      },
      {
        "area": "인증",
        "choice": "서버 관리 세션 방식: Python 표준 라이브러리 hashlib(PBKDF2)로 비밀번호 해시, secrets로 로그인 토큰 생성",
        "reason": "추가 패키지 없이 비밀번호를 안전하게 저장하고 로그인 상태를 유지할 수 있다.",
        "origin": "explicit"
      }
    ],
    "service_components_and_integrations": "웹 화면, API 서버, 데이터베이스로 구성하고 외부 연동은 없다.",
    "access_install_and_run": "설치 없이 사내망에서 웹 주소로 접속한다."
  },
  "user_experience": {
    "flow": "처음 쓰는 직원은 회원가입 화면에서 계정을 만들고 로그인한다.\n로그인하면 도서 목록에서 책을 검색하고, 대여 가능한 책이면 대여 버튼을 눌러 빌린다.\n다 읽으면 도서 목록에서 자기가 빌린 책을 반납한다.\n새 책은 도서 등록에서 추가한 뒤 도서 목록으로 돌아온다.\n다 쓰면 로그아웃한다.",
    "screens": [
      {
        "id": null,
        "screen_or_step": "로그인",
        "displayed_information": "입력 오류 안내\n회원가입 화면으로 가는 링크",
        "input_fields": [
          "아이디",
          "비밀번호"
        ],
        "user_action": "로그인 버튼 누르기\n회원가입 링크 누르기",
        "next_screen": "도서 목록\n회원가입",
        "related_features": [
          "FEAT-002"
        ]
      },
      {
        "id": null,
        "screen_or_step": "회원가입",
        "displayed_information": "입력 오류 안내\n로그인 화면으로 가는 링크",
        "input_fields": [
          "아이디",
          "비밀번호",
          "비밀번호 확인",
          "이름"
        ],
        "user_action": "가입 버튼 누르기\n로그인 링크 누르기",
        "next_screen": "로그인",
        "related_features": [
          "FEAT-001"
        ]
      },
      {
        "id": null,
        "screen_or_step": "도서 목록",
        "displayed_information": "내 이름\n책 제목\n저자\n대여 상태\n빌린 사람 이름\n반납 예정일",
        "input_fields": [
          "검색어"
        ],
        "user_action": "검색하기\n대여 버튼 누르기\n반납 버튼 누르기\n책 등록 버튼 누르기\n로그아웃 버튼 누르기",
        "next_screen": "도서 등록\n로그인",
        "related_features": [
          "FEAT-003",
          "FEAT-005",
          "FEAT-006",
          "FEAT-002"
        ]
      },
      {
        "id": null,
        "screen_or_step": "도서 등록",
        "displayed_information": "입력 오류 안내",
        "input_fields": [
          "제목",
          "저자"
        ],
        "user_action": "내용을 입력하고 등록 버튼 누르기",
        "next_screen": "도서 목록",
        "related_features": [
          "FEAT-004"
        ]
      }
    ],
    "design_links": []
  },
  "policies": {
    "eligibility_and_permissions": "회원가입은 누구나 할 수 있다.\n도서 목록, 등록, 대여, 반납은 로그인한 직원만 할 수 있다.\n반납은 그 책을 빌린 본인만 할 수 있다.",
    "behavior_and_state_changes": "책은 등록하면 '대여 가능', 빌리면 '대여 중', 반납하면 다시 '대여 가능' 상태가 된다.\n책 한 권은 한 번에 한 사람만 빌릴 수 있다.\n로그인하면 토큰을 받고, 로그아웃하면 그 토큰은 더 쓸 수 없다.\n저장에 실패하면 상태를 바꾸지 않고 다시 시도하게 한다.",
    "exceptions": [
      {
        "condition": "이미 있는 아이디로 회원가입하려고 함",
        "system_response": "계정을 만들지 않는다.",
        "user_guidance": "\"이미 사용 중인 아이디입니다\"라고 보여 준다.",
        "recovery": "입력한 이름을 유지하고 다른 아이디를 입력하게 한다.",
        "related_features": [
          "FEAT-001"
        ]
      },
      {
        "condition": "비밀번호와 비밀번호 확인이 다름",
        "system_response": "계정을 만들지 않는다.",
        "user_guidance": "\"비밀번호가 서로 다릅니다\"라고 보여 준다.",
        "recovery": "비밀번호를 다시 입력하게 한다.",
        "related_features": [
          "FEAT-001"
        ]
      },
      {
        "condition": "아이디나 비밀번호가 틀림",
        "system_response": "로그인하지 않는다.",
        "user_guidance": "\"아이디 또는 비밀번호가 맞지 않습니다\"라고 보여 준다.\n아이디와 비밀번호 가운데 무엇이 틀렸는지는 알려 주지 않는다.",
        "recovery": "입력한 아이디를 유지하고 비밀번호를 다시 입력하게 한다.",
        "related_features": [
          "FEAT-002"
        ]
      },
      {
        "condition": "로그인하지 않았거나 토큰이 더 쓸 수 없는 상태에서 도서 화면이나 API에 접근함",
        "system_response": "요청을 처리하지 않는다 (API는 401로 응답한다).",
        "user_guidance": "로그인 화면으로 이동한다.",
        "recovery": "다시 로그인하게 한다.",
        "related_features": [
          "FEAT-002",
          "FEAT-003"
        ]
      },
      {
        "condition": "이미 대여 중인 책을 빌리려고 함",
        "system_response": "대여 기록을 저장하지 않는다.",
        "user_guidance": "\"이미 대여 중인 책입니다\"라고 보여 준다.",
        "recovery": "목록을 새로 불러와 지금 상태를 보여 준다.",
        "related_features": [
          "FEAT-005"
        ]
      },
      {
        "condition": "다른 사람이 빌린 책을 반납하려고 함",
        "system_response": "반납 처리하지 않는다.",
        "user_guidance": "\"본인이 빌린 책만 반납할 수 있습니다\"라고 보여 준다.",
        "recovery": "목록을 새로 불러와 지금 상태를 보여 준다.",
        "related_features": [
          "FEAT-006"
        ]
      },
      {
        "condition": "제목 없이 책을 등록하려고 함",
        "system_response": "책을 등록하지 않는다.",
        "user_guidance": "\"제목을 입력해 주세요\"라고 보여 준다.",
        "recovery": "입력한 저자를 유지하고 제목을 입력하게 한다.",
        "related_features": [
          "FEAT-004"
        ]
      }
    ],
    "open_considerations": [
      "비밀번호 찾기는 출시 후에 검토한다.",
      "연체 알림은 출시 후에 검토한다.",
      "예약 대기는 출시 후에 검토한다."
    ]
  },
  "data_rules": {
    "fields": [
      {
        "name": "아이디",
        "purpose": "로그인",
        "source": "사용자 입력",
        "format_and_structure": "영문 소문자와 숫자 4~20자",
        "required": true,
        "related_features": [
          "FEAT-001",
          "FEAT-002"
        ]
      },
      {
        "name": "비밀번호",
        "purpose": "로그인",
        "source": "사용자 입력",
        "format_and_structure": "8~64자.",
        "required": true,
        "related_features": [
          "FEAT-001",
          "FEAT-002"
        ]
      },
      {
        "name": "이름",
        "purpose": "화면 위에 표시하고, 빌린 사람으로 기록",
        "source": "사용자 입력",
        "format_and_structure": "20자 이하 글자",
        "required": true,
        "related_features": [
          "FEAT-001",
          "FEAT-005",
          "FEAT-003"
        ]
      },
      {
        "name": "로그인 토큰",
        "purpose": "로그인 상태 유지",
        "source": "시스템이 로그인할 때 만듦",
        "format_and_structure": "추측할 수 없는 임의 문자열, 만든 뒤 12시간 동안 유효",
        "required": true,
        "related_features": [
          "FEAT-002"
        ]
      },
      {
        "name": "책 제목",
        "purpose": "목록 표시와 검색",
        "source": "사용자 입력",
        "format_and_structure": "100자 이하 글자",
        "required": true,
        "related_features": [
          "FEAT-003",
          "FEAT-004"
        ]
      },
      {
        "name": "저자",
        "purpose": "목록 표시",
        "source": "사용자 입력",
        "format_and_structure": "50자 이하 글자",
        "required": false,
        "related_features": [
          "FEAT-003",
          "FEAT-004"
        ]
      },
      {
        "name": "대여 상태",
        "purpose": "빌릴 수 있는지 구분",
        "source": "시스템이 대여와 반납에 따라 바꿈",
        "format_and_structure": "대여 가능, 대여 중 가운데 하나",
        "required": true,
        "related_features": [
          "FEAT-003",
          "FEAT-005",
          "FEAT-006"
        ]
      },
      {
        "name": "대여 기록",
        "purpose": "누가 언제 빌리고 반납했는지 남김",
        "source": "시스템이 대여와 반납할 때 기록",
        "format_and_structure": "책, 빌린 사람 계정, 대여일, 반납 예정일(대여일에서 14일 뒤), 반납일",
        "required": true,
        "related_features": [
          "FEAT-003",
          "FEAT-005",
          "FEAT-006"
        ]
      }
    ],
    "storage_and_management": "계정, 책, 대여 기록은 데이터베이스에 저장한다.\n반납한 대여 기록도 지우지 않고 반납일과 함께 남긴다.\n비밀번호 원문은 저장하지 않고 해시만 저장한다.\n비밀번호 원문과 토큰은 로그에 남기지 않는다.",
    "input_validation": "아이디, 이름, 제목은 앞뒤 공백을 뺀 뒤 검사한다.\n아이디는 대소문자를 구분하지 않고 소문자로 저장한다.\n검색은 영문 대소문자를 구분하지 않는다.",
    "error_and_integrity_handling": "아이디는 중복될 수 없다.\n한 책에 반납하지 않은 대여 기록은 하나만 있을 수 있다.\n저장에 실패하면 상태를 바꾸지 않고 다시 시도하게 한다."
  },
  "release_plan": {
    "milestones": [
      {
        "stage": "개발",
        "schedule": "2026-12-10 ~ 2026-12-11",
        "owner": "김하나",
        "deliverable": "사내 도서 대여 웹 서비스",
        "completion_criteria": "여섯 기능의 완료 기준을 모두 통과한다."
      },
      {
        "stage": "출시",
        "schedule": "2026-12-14",
        "owner": "이두리",
        "deliverable": "사내 접속 주소",
        "completion_criteria": "직원이 주소로 접속해 회원가입, 로그인하고 책을 빌리고 반납할 수 있다."
      }
    ],
    "pre_launch_checks": [
      "로그인하지 않으면 도서 화면에 들어갈 수 없는지, 다른 사람이 빌린 책을 반납할 수 없는지, 대여 중인 책이 다시 대여되지 않는지 확인한다."
    ],
    "post_launch_checks": [
      "출시 3개월 뒤 행방을 모르는 책 수가 0권인지 확인한다. 지표는 행방을 모르는 책 수이며, 분기 말에 책장의 실제 책과 저장된 대여 기록을 비교한다. 현재값은 9권, 목표값은 0권이다."
    ],
    "glossary_and_references": [
      {
        "name": "대여 중",
        "definition": "책에 반납하지 않은 대여 기록이 있는 상태",
        "url": null
      },
      {
        "name": "로그인 토큰",
        "definition": "로그인한 직원임을 확인하려고 요청마다 함께 보내는 값",
        "url": null
      }
    ]
  }
}
```