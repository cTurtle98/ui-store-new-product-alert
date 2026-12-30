# Python classes that represent the Ui store's JSON schema
# WIP: Not entirely valid Python ATM.

"""The anonymous top-level object that contains the responses

There are actually several of these in the JSON document. I'm not sure that's
valid without wrapping them in square brackets `[]` and separating them with
commas. Oh well.

"""
class TopObject:
    pageProps: PageProps
    n_ssp: bool


class PageProps:
    referer: Option[]
    isStoreAppView: bool
    storeAppEventVersion: Option[]
    deviceType: str
    appPlatform: Option[]
    embedSource: Option[]
    embedReturnUrl: Option[]
    embedMotif: Option[]
    subCategories: list[SubCategories]
    queryParams: QueryParams
    universalOpticsProducts: list[]
    storeId: str
    language: str
    hasUiCare: bool
    countryTaxRate: Option[]
    translationModule: Option[]


class SubCategories:
    identifier: str # JSON key is "id", but that gets highlighted by my IDE. Hence "ident..."
    canShowCompareView: bool
    hasNewNavigationLayout: bool
    products: list[StorefrontProduct]
    sections: Option[]
    fullProducts: Option[]
    useCases: list[]


class QueryParams:
    category: str


"""Part of the `class SubCategories` chunk"""
class StorefrontProduct:
    class EnumSurchargeTypes(Enum):
        UNKNOWN = 0 # Unknown to this codebase. Hopefully the variant is known to Ubiquiti.
        MEMORY = 1

    class EnumAvailabilityStatus(Enum):
        UNKNOWN = 0
        AVAILABLE = 1
        # TODO: Find and enumerate the other statuses

    identifier: str # Shaped like a UUID
    slug: str
    historicalSlugs: list[str]
    name: str
    displaySku: str
    title: str
    shortTitle: str
    shortDescription: str
    collectionSlug: str
    organizationalCollectionSlug: Option[]
    technicalSpecification: TechSpec
    proCollectionSlug: Option[]
    options: list[]
    taxRate: Option[]
    hasTaxIncludedPrice: bool
    productSurchargeTypes: list[EnumSurchargeTypes]
    minDisplayPrice: Money
    minDisplayPriceWithSurcharges: Money
    minDisplayRegularPrice: Option[]
    status: EnumAvailabilityStatus
    thumbnail: Asset
    croppedThumbnail: Option[] # null in JSON, presumably this is a `class Asset` instance
    modelMedia: Gallery 
    tags: list[ProductTag]
    variants: list[StorefrontProductVariant]
    subcategoryId: str
    linkedProducts: list[]


class TechSpec:
    pass


class Money:
    class Currency(Enum):
        UNKNOWN = 0 # Unknown to this code base.
        USD = 1

    amount: int
    currency: EnumCurrency


"""Visual Asset, like a thumbnail. First appears in the `class Product`"""
class Asset:
    identifier: str # TODO: UUID class
    url: str # TODO: URL class
    height: int
    width: int
    mimeType: str # TODO: mimetype class?


"""First used in `class Product`

Defines an associated `class GalleryItem`
"""
class Gallery:
    class GalleryItem:
        pass
    
    identifier: str # Not a UUID, but maybe contains one? "UUID:Category" or something.
    items: list[GalleryItem]


class ProductTag:
    name: str


class StorefrontProductVariant:
    identifier: str # TODO: UUID?
    slug: str
    sku: str
    displaySku: str
    hasUiCare: bool
    displayPrice: Money
    displayPriceWithSurcharges: Money
    displayRegularPrice: Option[]
    campaignDiscounts: list[]
    bundleDiscounts: list[]
    availableInOtherStores: list[]
    isVisibleInStore: bool
    optionValue:ids: list[]
    status: str # TODO: enum, "Available" and "Unavailable", maybe more?
    isPreOrderQueueFull: bool
    preOrderCustomerCap: Option[]
    preOrderPurchaseWindowHours: Option[]
    PreOrderLaunchDate: Option[]
    soldOutAt: Option[]
    restorEtaAt: Option[]


