from .models import AuditLog

def get_client_ip(request):
    if not request:
        return ''
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR', '')
    return ip

def log_action(user, action, module, object_id='', object_repr='', details='', request=None):
    try:
        ip = get_client_ip(request)
        AuditLog.objects.create(
            user=user if user and user.is_authenticated else None,
            action=action,
            module=module,
            object_id=str(object_id),
            object_repr=str(object_repr)[:250],
            details=str(details),
            ip_address=ip
        )
    except Exception as e:
        print(f"Failed to log audit action: {e}")
