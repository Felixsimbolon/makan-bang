import json
from pyexpat.errors import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from rate_review.models import RateReview
from rate_review.forms import RateReviewForm    
from katalog.models import Product
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse
from django.core import serializers
from django.contrib.auth.decorators import login_required
from django.db.models import Avg  # Ini yang benar untuk agregasi rata-rata
from django.http import HttpResponseRedirect, JsonResponse
from django.utils import timezone
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from django.contrib.auth.models import User


@login_required(login_url="authentication:login")
def submit_review(request, id):
    product = get_object_or_404(Product, id=id)

    # Cek jika user sudah memberikan review untuk produk ini
    if RateReview.objects.filter(user=request.user, product=product).exists():
        return redirect('rate_review:product_detail', id=id)  # Redirect jika sudah ada review

    if request.method == "POST":
        rate = request.POST.get('rate')
        review_text = request.POST.get('review_text')

        # Buat review baru
        RateReview.objects.create(
            user=request.user,
            product=product,
            rate=rate,
            review_text=review_text
        )
        return redirect('rate_review:product_detail', id=id)

def product_detail(request, id):
    product = get_object_or_404(Product, id=id)
    reviews = product.reviews.all()  # Mengambil semua review untuk produk ini

    # Hitung rata-rata rating dan total rating per bintang
    total_reviews = reviews.count()
    if total_reviews > 0:
        average_rate = reviews.aggregate(Avg('rate'))['rate__avg']
        star_counts = {
            i: reviews.filter(rate=i).count() for i in range(1, 6)
        }
    else:
        average_rate = 0
        star_counts = {i: 0 for i in range(1, 6)}
    filled_percentage = (average_rate - int(average_rate)) * 100

    # Cek jika user sudah pernah review produk ini
    if request.user.is_authenticated:
        user_has_reviewed = RateReview.objects.filter(user=request.user, product=product).exists()
    else:
        user_has_reviewed = False

    return render(request, 'product_detail.html', {
        "product": product,
        'reviews': reviews,
        'average_rate': average_rate,
        'star_counts': star_counts,
        'total_reviews': total_reviews,
        'filled_percentage': filled_percentage,
        'user_has_reviewed': user_has_reviewed,  # Status untuk menampilkan form atau tidak
    })

@login_required(login_url="authentication:login")
def user_rating(request):
    # Mendapatkan semua review yang dibuat oleh user yang sedang login
    user_reviews = RateReview.objects.filter(user=request.user)
    context = {
        'user_reviews': user_reviews,
    }
    return render(request, 'user_rating.html', context)


@csrf_exempt
def create_review_flutter(request):
    if request.method == 'POST':
        try:
            # Parse JSON data from the request body
            data = json.loads(request.body)
            product_id = data.get('fields', {}).get('product')  # Pastikan produk ID dikirimkan di body request

            # Cek apakah product_id ada
            if not product_id:
                return JsonResponse({"status": "error", "message": "Product ID is missing"}, status=400)

            # Ambil produk berdasarkan ID
            product = get_object_or_404(Product, pk=product_id)
            print(product_id)

            if RateReview.objects.filter(user=request.user, product=product).exists():
                return JsonResponse({"status": "error", "message": "Review already exists"}, status=400)
            else:
                review = RateReview.objects.create(
                    product=product_id,
                    user=request.user,  # Gunakan pengguna saat ini
                    rate=data['rate'],
                    review_text=data['review'],
                )
                review.save()
                return JsonResponse({"status": "success"}, status=200)
        except Exception as e:
            # Handle errors and return an error response
            return JsonResponse({"status": "error", "message": str(e)}, status=400)
    else:
        # Return an error response for unsupported methods
        return JsonResponse({"status": "error", "message": "Invalid request method"}, status=401)
    
def show_review_flutter(request):
    review = RateReview.objects.all()
    data = []
    for item in review:
        each_data = {
            'pk': item.review.pk,
            'product': item.product.pk,
            'rate': item.review.rate,
            'review_text': item.review.review_text,
            'user': item.review.user.username,
            'date': item.review.date,
        }
        item.append(each_data)

    return HttpResponse(json.dumps(data), content_type="application/json")

@csrf_exempt
def delete_review_flutter(request, id):
    try:
        # Get product by id
        reviews = RateReview.objects.get(pk=id)
        # Delete the product
        reviews.delete()
        
        return JsonResponse({
            "status": "success",
            "message": "Product deleted successfully!"
        }, status=200)
    except Product.DoesNotExist:
        return JsonResponse({
            "status": "error",
            "message": "Product not found!"
        }, status=404)
    except Exception as e:
        return JsonResponse({
            "status": "error",
            "message": str(e)
        }, status=500)
@csrf_exempt
def edit_review_flutter(request, id):
    if request.method == 'POST':
        try:
            # Parse JSON data dari request body
            data = json.loads(request.body)
            
            # Ambil instance produk berdasarkan UUID
            product_id = data.get("product")
            product_instance = get_object_or_404(Product, id=product_id)

            # Cari apakah review sudah ada
            rate_review, created = RateReview.objects.get_or_create(
                user=data.get("user"),
                product=product_instance,
            )

            # Perbarui nilai rating dan review_text
            rate_review.rate = data.get("rate")
            rate_review.review_text = data.get("review")
            rate_review.save()

            # Berikan respons berdasarkan operasi (baru atau edit)
            if created:
                message = "Review baru berhasil dibuat."
            else:
                message = "Review berhasil diperbarui."
            
            return JsonResponse({"status": "success", "message": message}, status=200)

        except Product.DoesNotExist:
            return JsonResponse({"status": "error", "message": "Product not found"}, status=404)
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=400)

    else:
        return JsonResponse({"status": "error", "message": "Invalid request method"}, status=401)


@csrf_exempt
@login_required(login_url="authentication:login")
def delete_review(request, review_id):
    review = get_object_or_404(RateReview, id=review_id, user=request.user)

    review.delete()
    return HttpResponseRedirect(reverse('rate_review:product_detail', args=[review.product.id]))

@csrf_exempt
@login_required(login_url="authentication:login")
def edit_review(request, review_id):
    review = get_object_or_404(RateReview, id=review_id)
    product = get_object_or_404(Product, id=review.product_id)  # Ambil produk terkait dengan review

    if request.method == 'POST':
        form = RateReviewForm(request.POST, instance=review)
        if form.is_valid():
            form.save()
            return redirect('rate_review:product_detail', id=review.product_id)  # Redirect ke halaman detail produk
    else:
        form = RateReviewForm(instance=review)

    return render(request, 'edit_review.html', {'form': form, 'review': review, 'product': product})  # Sertakan product dalam konteks

@csrf_exempt
@login_required(login_url="authentication:login")
def show_xml(request):
    data = Product.objects.filter(user=request.user)
    return HttpResponse(serializers.serialize("xml", data), content_type="application/xml")

@csrf_exempt
@login_required(login_url="authentication:login")
def show_json(request):
    data = Product.objects.filter(user=request.user)
    return HttpResponse(serializers.serialize("json", data), content_type="application/json")

@csrf_exempt
@login_required(login_url="authentication:login")
def show_xml_by_id(request, id):
    data = Product.objects.filter(pk=id)
    return HttpResponse(serializers.serialize("xml", data), content_type="application/xml")

@csrf_exempt
@login_required(login_url="authentication:login")
def show_json_by_id(request, id):
    data = Product.objects.filter(pk=id)
    return HttpResponse(serializers.serialize("json", data), content_type="application/json")

@csrf_exempt
@login_required(login_url="authentication:login")
def show_xml(request):
    data = RateReview.objects.filter(user=request.user)
    return HttpResponse(serializers.serialize("xml", data), content_type="application/xml")

@csrf_exempt
@login_required(login_url="authentication:login")
def show_json(request):
    data = RateReview.objects.filter(user=request.user)
    return HttpResponse(serializers.serialize("json", data), content_type="application/json")

@csrf_exempt
@login_required(login_url="authentication:login")
def show_xml_by_id(request, id):
    data = RateReview.objects.filter(pk=id)
    return HttpResponse(serializers.serialize("xml", data), content_type="application/xml")


@csrf_exempt  # Nonaktifkan CSRF hanya jika menggunakan token di sisi Flutter
def submit_review_flutter(request):
    if request.method == "POST":
        try:
            # Parsing data JSON dari Flutter
            data = json.loads(request.body)
            user = data.get('user')
            product_id = data.get('product')
            rate = data.get('rate')
            review_text = data.get('review')

            product = Product.objects.get(id=product_id)
            # print(RateReview.objects.filter(user=user, product=product).exists())

            if RateReview.objects.filter(user=user, product=product).exists():
                # print("Review already exists!")
                return JsonResponse({'status': 'error', 'message': '0'})
                
            elif RateReview.objects.filter(user=user, product=product).exists()!= True:
                # print("Review we made !")
                RateReview.objects.create(
                    user=user,
                    product=product,
                    rate=rate,
                    review_text=review_text
                )

                return JsonResponse({'status': 'success', 'message': 'Review submitted successfully'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
    return JsonResponse({'status': 'error', 'message': 'Invalid request method'})

@csrf_exempt
def product_detail_json(request, id):
    data = RateReview.objects.filter(product=id)
    return HttpResponse(serializers.serialize("json", data), content_type="application/json")
    
@csrf_exempt
def check_review_status(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            user = data.get("user")
            product_id = data.get("product")

            product = get_object_or_404(Product, pk=product_id)
            review_exists = RateReview.objects.filter(user=user, product=product).exists()

            return JsonResponse({"status": "success", "review_exists": review_exists})
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)})
    return JsonResponse({"status": "error", "message": "Invalid request method"})