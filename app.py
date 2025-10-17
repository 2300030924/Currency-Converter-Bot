from flask import Flask, request, jsonify
import requests

app = Flask(__name__)


@app.route('/', methods=['POST'])
def index():
    data = request.get_json()

    # Extract currencies and amount from Dialogflow request
    source_currency = data['queryResult']['parameters']['unit-currency']['currency']
    amount = data['queryResult']['parameters']['unit-currency']['amount']
    target_currency = data['queryResult']['parameters']['currency-name']

    # Get conversion factor using new API
    cf = fetch_conversion_factor(source_currency, target_currency)
    final_amount = amount * cf
    final_amount = round(final_amount, 2)

    # Send response back to Dialogflow
    response = {
        'fulfillmentText': "{} {} is {} {}".format(amount, source_currency, final_amount, target_currency)
    }
    return jsonify(response)


# 🔹 CHANGED FUNCTION
def fetch_conversion_factor(source, target):
    # Instead of free.currconv.com, now use exchangerate-api
    # Make the base currency = source
    url = f"https://api.exchangerate-api.com/v4/latest/{source}"

    response = requests.get(url)
    data = response.json()

    # Extract the rate for the target currency
    if "rates" in data and target in data["rates"]:
        return data["rates"][target]
    else:
        raise ValueError(f"Conversion rate not available for {source} to {target}")


if __name__ == "__main__":
    app.run(debug=True)
