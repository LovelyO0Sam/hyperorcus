
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e06d71c(void)

{
  undefined4 uVar1;
  int iVar2;
  undefined4 unaff_r4;
  undefined8 uVar3;
  
  if ((*DAT_0e06d748 == '\0') ||
     (iVar2 = FUN_0e08046a(DAT_0e06d74c), uVar1 = DAT_0e06d754, iVar2 != 0)) {
    return;
  }
  *DAT_0e06d750 = 1;
  FUN_0e080470(uVar1,0);
  uVar3 = FUN_0e0682a8(0x1dcda37,0,1000,0,unaff_r4);
  FUN_0e07dba0(_DAT_0e06d208 + -0xb0,_DAT_0e06d208,(int)uVar3,(int)((ulonglong)uVar3 >> 0x20));
  return;
}

