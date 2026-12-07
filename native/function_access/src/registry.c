#include "ivh/function_access.h"
#include <ctype.h>
#include <string.h>
static int present(const char*s){return s&&s[0]!='\0';}
static int has(const char*t,const char*q){size_t i,j;if(!present(q))return 1;if(!present(t))return 0;for(i=0u;t[i];++i){for(j=0u;q[j];++j){unsigned char a=(unsigned char)t[i+j],b=(unsigned char)q[j];if(!a||tolower(a)!=tolower(b))break;}if(!q[j])return 1;}return 0;}
static int match(const fa_item*x,const char*q){return has(x->id,q)||has(x->name,q)||has(x->area,q)||has(x->entry_point,q)||has(x->boundary,q);}
const fa_item *fa_registry_items(size_t*n){extern const fa_item fa_project_items[];extern const size_t fa_project_item_count;if(n)*n=fa_project_item_count;return fa_project_items;}
const fa_item *fa_registry_find(const char*id){size_t n,i;const fa_item*a=fa_registry_items(&n);if(!present(id))return NULL;for(i=0u;i<n;++i)if(strcmp(a[i].id,id)==0)return &a[i];return NULL;}
size_t fa_registry_find_matches(const char*q,const fa_item**out,size_t cap){size_t n,i,h=0u;const fa_item*a=fa_registry_items(&n);for(i=0u;i<n;++i)if(match(&a[i],q)){if(out&&h<cap)out[h]=&a[i];++h;}return h;}
const char *fa_status_name(fa_status s){switch(s){case FA_STATUS_C_NATIVE:return "c-native";case FA_STATUS_HOST_ONLY:return "host-only";case FA_STATUS_PARTIAL:return "partial";case FA_STATUS_PLANNED:return "planned";case FA_STATUS_UNSUPPORTED:return "unsupported";default:return "invalid";}}
const char *fa_route_name(fa_route r){switch(r){case FA_ROUTE_C_API:return "C API";case FA_ROUTE_CLI:return "CLI";case FA_ROUTE_GUI:return "GUI";case FA_ROUTE_DOCUMENTATION:return "docs";case FA_ROUTE_NONE:return "none";default:return "invalid";}}
int fa_registry_validate(void){size_t n,i,j;const fa_item*a=fa_registry_items(&n);if(!a||!n)return 0;for(i=0u;i<n;++i){if(!present(a[i].id)||!present(a[i].name)||!present(a[i].area)||!present(a[i].entry_point)||!present(a[i].boundary)||a[i].status<FA_STATUS_C_NATIVE||a[i].status>FA_STATUS_UNSUPPORTED||a[i].route<FA_ROUTE_C_API||a[i].route>FA_ROUTE_NONE)return 0;for(j=i+1u;j<n;++j)if(strcmp(a[i].id,a[j].id)==0)return 0;}return 1;}
