"""Validação e representação das áreas e dos usuários do banco."""

from datetime import date
import math

from flask import abort


def text_value(body, key, maximum=80, optional=False):
    value = body.get(key, "")
    if not isinstance(value, str) or len(value.strip()) > maximum:
        abort(400, description=f"Valor inválido para {key}.")
    value = value.strip()
    if not value and not optional:
        abort(400, description=f"Preencha {key}.")
    return value


def area_values(body):
    name = text_value(body, "name")
    try:
        hectares = float(body["area"])
        flow = float(body["flow"])
        city = int(body["city"])
        sensors = int(body.get("sensors", 1))
        planting = date.fromisoformat(body["planting"])
        last = date.fromisoformat(body["lastIrrigation"])
    except (ValueError, TypeError, KeyError, OverflowError):
        abort(400, description="Confira datas, município, área, vazão e sensores.")
    if (not math.isfinite(hectares) or not math.isfinite(flow)
            or not 0 < hectares <= 1000000 or not 0 < flow <= 1000000
            or not 0 <= sensors <= 10000):
        abort(400, description="Área e vazão devem ser positivas e finitas.")
    for key, allowed in {
        "soil": ("arenoso", "medio", "argiloso"),
        "system": ("gotejamento", "micro", "aspersao", "sulco"),
        "phase": ("ini", "cresc", "prod", "final"),
    }.items():
        if body.get(key) not in allowed:
            abort(400, description=f"Valor inválido para {key}.")
    crop = text_value(body, "crop", 40)
    return (name, city, crop, hectares, flow, body["soil"], body["system"],
            body["phase"], planting, last, sensors)


def area_json(row):
    return dict(id=row["id"], name=row["nome"], city=row["municipio_id"],
                crop=row["cultura_id"], area=row["hectares"], flow=row["vazao_m3h"],
                soil=row["solo"], system=row["sistema"], phase=row["fase"],
                planting=row["plantio"].isoformat(),
                lastIrrigation=row["ultima_irrigacao"].isoformat(),
                sensors=row["sensores"], version=row["versao"],
                clientKey=row["client_key"], createdAt=row["criado_em"].isoformat())


def profile(row):
    return dict(username=row["username"], name=row["nome"], farmName=row["fazenda"],
                cityId=row["municipio_id"], community=row["comunidade"],
                producerTitle=row["tratamento"], role=row["papel"])
