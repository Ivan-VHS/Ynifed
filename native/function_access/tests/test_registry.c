#include "ivh/function_access.h"
#include <assert.h>
#include <stddef.h>
int main(void){size_t n=0u;const fa_item*a=fa_registry_items(&n);const fa_item*m[8];assert(fa_registry_validate());assert(a&&n>0u);assert(fa_registry_find(a[0].id)==a);assert(fa_registry_find_matches("",m,8u)==n);assert(fa_registry_find_matches("missing-capability-id",m,8u)==0u);return 0;}
