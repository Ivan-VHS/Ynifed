#include "ivh/function_access.h"
#include <stdio.h>
#include <string.h>
static void row(const fa_item*x){printf("%-22s %-12s %-8s %s\n",x->id,fa_status_name(x->status),fa_route_name(x->route),x->name);}
static void usage(const char*p){printf("Native C Function Access\n%s list | search <text> | show <id> | check\n",p);}
int main(int argc,char**argv){size_t n,i;const fa_item*a=fa_registry_items(&n);if(!fa_registry_validate()){fputs("invalid registry\n",stderr);return 2;}if(argc<2){usage(argv[0]);return 0;}if(!strcmp(argv[1],"check")){printf("valid: %zu entries\n",n);return 0;}if(!strcmp(argv[1],"list")){for(i=0u;i<n;++i)row(&a[i]);return 0;}if(!strcmp(argv[1],"search")&&argc>2){const fa_item*m[256];size_t h=fa_registry_find_matches(argv[2],m,256u),s=h<256u?h:256u;for(i=0u;i<s;++i)row(m[i]);printf("%zu matches\n",h);return h?0:1;}if(!strcmp(argv[1],"show")&&argc==3){const fa_item*x=fa_registry_find(argv[2]);if(!x)return 1;printf("%s\n%s\n%s\n%s\n%s\n%s\n",x->name,x->area,fa_status_name(x->status),fa_route_name(x->route),x->entry_point,x->boundary);return 0;}usage(argv[0]);return 2;}
