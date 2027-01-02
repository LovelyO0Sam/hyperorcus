
void FUN_0e03ed48(ushort *param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  undefined1 uVar2;
  code *pcVar3;
  undefined1 local_c;
  undefined3 uStack_b;
  undefined4 uStack_8;
  
  pcVar3 = (code *)*DAT_0e03eda4;
  if (pcVar3 == (code *)0x0) {
    return;
  }
  if (*(char *)(DAT_0e03eda4 + 1) == '\0') {
    return;
  }
  if ((int)((uint)*param_1 << 0x11) < 0) {
    uVar2 = 5;
    goto LAB_0e03ed5c;
  }
  switch(*param_1) {
  case 0xb01:
    uVar2 = 0;
    break;
  case 0xb02:
    uVar2 = 1;
    break;
  case 0xb03:
    uVar2 = 2;
    break;
  case 0xb04:
    uVar2 = 3;
    break;
  case 0xb05:
    uVar2 = 4;
    uVar1 = *(undefined4 *)(param_1 + 1);
    goto LAB_0e03ed66;
  default:
    goto switchD_0e03ed78_default;
  }
LAB_0e03ed5c:
  uVar1 = *(undefined4 *)(param_1 + 1);
LAB_0e03ed66:
  _local_c = CONCAT31((int3)((uint)param_2 >> 8),uVar2);
  uStack_8 = param_3;
  (*pcVar3)(&local_c,uVar1,uVar2,pcVar3,param_1);
switchD_0e03ed78_default:
  return;
}

