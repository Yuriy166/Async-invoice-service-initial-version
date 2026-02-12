from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.invoices import InvoiceRequest, InvoiceResponse
from app.services.invoice_service import InvoiceService

router = APIRouter()


@router.post("/invoices", response_model=InvoiceResponse)
async def create_invoice(
    request: InvoiceRequest, db: AsyncSession = Depends(get_db)
):
    try:
        invoice_service = InvoiceService(db)
        invoice = await invoice_service.create_invoice(
            request_id=request.request_id,
            user_id=request.user_id,
            amount=request.amount,
            currency=request.currency,
            callback_url=str(request.callback_url),
            payload=request.payload,
        )

        return InvoiceResponse(
            ok=True,
            request_id=invoice.request_id,
            invoice_id=invoice.id,
            original={"amount": float(invoice.amount), "currency": invoice.currency},
            converted={
                "amount": float(invoice.converted_amount),
                "currency": invoice.converted_currency,
            },
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
