from app.models import ApplicationStatus, ApprovalAction
from typing import Dict, List, Tuple


TRANSITIONS: Dict[ApplicationStatus, List[Tuple[ApprovalAction, ApplicationStatus]]] = {
    ApplicationStatus.PENDING: [
        (ApprovalAction.APPROVE, ApplicationStatus.APPROVED),
        (ApprovalAction.REJECT, ApplicationStatus.REJECTED),
    ],
    ApplicationStatus.APPROVED: [],
    ApplicationStatus.REJECTED: [],
    ApplicationStatus.USED: [],
    ApplicationStatus.CANCELLED: [],
}


def can_transition(
    current_status: ApplicationStatus,
    action: ApprovalAction
) -> bool:
    allowed_actions = TRANSITIONS.get(current_status, [])
    return any(act == action for act, _ in allowed_actions)


def get_next_status(
    current_status: ApplicationStatus,
    action: ApprovalAction
) -> ApplicationStatus:
    allowed_actions = TRANSITIONS.get(current_status, [])
    for act, next_status in allowed_actions:
        if act == action:
            return next_status
    raise ValueError(f"无法从状态 {current_status} 执行操作 {action}")


def can_use_seal(status: ApplicationStatus) -> bool:
    return status == ApplicationStatus.APPROVED


def can_upload_archive(status: ApplicationStatus) -> bool:
    return status == ApplicationStatus.APPROVED


def is_terminal_status(status: ApplicationStatus) -> bool:
    return status in [
        ApplicationStatus.REJECTED,
        ApplicationStatus.USED,
        ApplicationStatus.CANCELLED,
    ]
