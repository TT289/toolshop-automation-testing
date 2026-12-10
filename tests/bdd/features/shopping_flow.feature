Feature: Shopping cart end-to-end flow
  As a Toolshop customer
  I want to search for a product, view its details, add it to my cart, and verify the cart contents
  So that I can be confident my selected items and quantities are accurately recorded

  @bdd @regression @ui
  Scenario Outline: Search product, inspect detail, add to cart, and verify cart
    Given the customer is on the Toolshop home page
    When the customer searches for "<product_name>"
    And the customer opens the product "<product_name>" from search results
    And the customer sets product quantity to <quantity> and adds it to the cart
    And the customer navigates to the shopping cart
    Then the shopping cart should display "<product_name>" with quantity <quantity> and accurate subtotal

    Examples:
      | product_name | quantity |
      | Bolt Cutters | 1        |
      | Claw Hammer  | 2        |
