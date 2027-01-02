
void FUN_0e08034c(undefined4 param_1)

{
  undefined4 *puVar1;
  undefined4 uVar2;
  
  switch(param_1) {
  case 1:
    uVar2 = 1;
    break;
  case 2:
    uVar2 = 2;
    break;
  case 3:
    uVar2 = 3;
    break;
  case 4:
    uVar2 = 4;
    break;
  default:
    return;
  }
  uVar2 = FUN_0e0708e8(uVar2);
  puVar1 = DAT_0e06a86c;
  DAT_0e06a86c[1] = 1;
  puVar1[3] = 1;
  puVar1[0x152] = uVar2;
  puVar1[0x151] = 0x3c;
  *puVar1 = 1;
  return;
}

