from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Row, Column, Submit, Div, HTML
from .models import Order, ShippingAddress

class CheckoutForm(forms.ModelForm):
    # Billing Information
    billing_first_name = forms.CharField(max_length=50, widget=forms.TextInput(attrs={'placeholder': 'First Name'}))
    billing_last_name = forms.CharField(max_length=50, widget=forms.TextInput(attrs={'placeholder': 'Last Name'}))
    billing_email = forms.EmailField(widget=forms.EmailInput(attrs={'placeholder': 'Email Address'}))
    billing_phone = forms.CharField(max_length=15, widget=forms.TextInput(attrs={'placeholder': 'Phone Number'}))
    billing_address = forms.CharField(widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'Street Address'}))
    billing_city = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'placeholder': 'City'}))
    billing_country = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'placeholder': 'Country'}))
    billing_postal_code = forms.CharField(max_length=20, widget=forms.TextInput(attrs={'placeholder': 'Postal Code'}))
    
    # Shipping Information
    shipping_first_name = forms.CharField(required=False, max_length=50, widget=forms.TextInput(attrs={'placeholder': 'First Name'}))
    shipping_last_name = forms.CharField(required=False, max_length=50, widget=forms.TextInput(attrs={'placeholder': 'Last Name'}))
    shipping_address = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'Street Address'}))
    shipping_city = forms.CharField(required=False, max_length=100, widget=forms.TextInput(attrs={'placeholder': 'City'}))
    shipping_country = forms.CharField(required=False, max_length=100, widget=forms.TextInput(attrs={'placeholder': 'Country'}))
    shipping_postal_code = forms.CharField(required=False, max_length=20, widget=forms.TextInput(attrs={'placeholder': 'Postal Code'}))
    
    # Options
    same_as_billing = forms.BooleanField(required=False, initial=True, 
                                       widget=forms.CheckboxInput(attrs={'id': 'same-as-billing'}))
    save_address = forms.BooleanField(required=False, 
                                    label="Save this address for future orders")
    
    # Payment method
    payment_method = forms.ChoiceField(
        choices=Order.PAYMENT_METHOD_CHOICES,
        widget=forms.RadioSelect,
        initial='online'
    )
    
    # Guest checkout
    guest_email = forms.EmailField(required=False, widget=forms.EmailInput(attrs={'placeholder': 'Email for order updates'}))

    class Meta:
        model = Order
        fields = [
            'billing_first_name', 'billing_last_name', 'billing_email', 'billing_phone',
            'billing_address', 'billing_city', 'billing_country', 'billing_postal_code',
            'shipping_first_name', 'shipping_last_name', 'shipping_address',
            'shipping_city', 'shipping_country', 'shipping_postal_code',
            'payment_method'
        ]

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Pre-fill form if user is authenticated
        if self.user and self.user.is_authenticated:
            self.fields['billing_first_name'].initial = self.user.first_name
            self.fields['billing_last_name'].initial = self.user.last_name
            self.fields['billing_email'].initial = self.user.email
            self.fields['billing_phone'].initial = self.user.phone
            self.fields['billing_address'].initial = self.user.address
            self.fields['billing_city'].initial = self.user.city
            self.fields['billing_country'].initial = self.user.country
            self.fields['billing_postal_code'].initial = self.user.postal_code
            
            # Hide guest email field for authenticated users
            del self.fields['guest_email']
        else:
            # For guest users, make guest_email required
            self.fields['guest_email'].required = True

        self.helper = FormHelper()
        self.helper.layout = Layout(
            HTML('<h4 class="mb-3">Billing Information</h4>'),
            Row(
                Column('billing_first_name', css_class='form-group col-md-6 mb-3'),
                Column('billing_last_name', css_class='form-group col-md-6 mb-3'),
                css_class='form-row'
            ),
            Row(
                Column('billing_email', css_class='form-group col-md-8 mb-3'),
                Column('billing_phone', css_class='form-group col-md-4 mb-3'),
                css_class='form-row'
            ),
            'billing_address',
            Row(
                Column('billing_city', css_class='form-group col-md-4 mb-3'),
                Column('billing_country', css_class='form-group col-md-4 mb-3'),
                Column('billing_postal_code', css_class='form-group col-md-4 mb-3'),
                css_class='form-row'
            ),
            
            HTML('<hr class="my-4">'),
            'same_as_billing',
            
            Div(
                HTML('<h4 class="mb-3">Shipping Information</h4>'),
                Row(
                    Column('shipping_first_name', css_class='form-group col-md-6 mb-3'),
                    Column('shipping_last_name', css_class='form-group col-md-6 mb-3'),
                    css_class='form-row'
                ),
                'shipping_address',
                Row(
                    Column('shipping_city', css_class='form-group col-md-4 mb-3'),
                    Column('shipping_country', css_class='form-group col-md-4 mb-3'),
                    Column('shipping_postal_code', css_class='form-group col-md-4 mb-3'),
                    css_class='form-row'
                ),
                css_id='shipping-section'
            ),
            
            HTML('<hr class="my-4">'),
            HTML('<h4 class="mb-3">Payment Method</h4>'),
            'payment_method',
            
            HTML('<hr class="my-4">') if not self.user or not self.user.is_authenticated else HTML(''),
            'guest_email' if not self.user or not self.user.is_authenticated else HTML(''),
            'save_address' if self.user and self.user.is_authenticated else HTML(''),
        )

    def clean(self):
        cleaned_data = super().clean()
        same_as_billing = cleaned_data.get('same_as_billing')

        if same_as_billing:
            cleaned_data['shipping_first_name'] = cleaned_data.get('billing_first_name')
            cleaned_data['shipping_last_name'] = cleaned_data.get('billing_last_name')
            cleaned_data['shipping_address'] = cleaned_data.get('billing_address')
            cleaned_data['shipping_city'] = cleaned_data.get('billing_city')
            cleaned_data['shipping_country'] = cleaned_data.get('billing_country')
            cleaned_data['shipping_postal_code'] = cleaned_data.get('billing_postal_code')
        else:
            required_shipping_fields = [
                'shipping_first_name', 'shipping_last_name', 'shipping_address',
                'shipping_city', 'shipping_country', 'shipping_postal_code'
            ]
            for field in required_shipping_fields:
                if not cleaned_data.get(field):
                    self.add_error(field, 'This field is required.')

        return cleaned_data

class GuestCheckoutForm(forms.Form):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'placeholder': 'Enter your email for order updates'})
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'email',
            Submit('submit', 'Continue as Guest', css_class='btn btn-primary')
        )

class ShippingAddressForm(forms.ModelForm):
    class Meta:
        model = ShippingAddress
        fields = ['first_name', 'last_name', 'address', 'city', 'country', 'postal_code', 'is_default']
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Row(
                Column('first_name', css_class='form-group col-md-6 mb-3'),
                Column('last_name', css_class='form-group col-md-6 mb-3'),
                css_class='form-row'
            ),
            'address',
            Row(
                Column('city', css_class='form-group col-md-4 mb-3'),
                Column('country', css_class='form-group col-md-4 mb-3'),
                Column('postal_code', css_class='form-group col-md-4 mb-3'),
                css_class='form-row'
            ),
            'is_default',
            Submit('submit', 'Save Address', css_class='btn btn-primary')
        )
