
void FUN_0e06e1bc(char *param_1)

{
  char cVar1;
  int iVar2;
  undefined4 *puVar3;
  undefined4 uVar4;
  int iVar5;
  int iVar6;
  code *pcVar7;
  
  iVar2 = DAT_0e06e244;
  if (param_1 == (char *)0x0) {
    return;
  }
  cVar1 = *param_1;
  iVar5 = (uint)*(byte *)(DAT_0e06e240 + 4) * 0xe9 + DAT_0e06e240;
  *(bool *)(iVar5 + 0x59) = cVar1 != '\0';
  iVar6 = *(int *)(iVar2 + 4);
  if (cVar1 == '\0') {
    if ((iVar6 == 0) || (pcVar7 = *(code **)(iVar6 + 0xf), pcVar7 == (code *)0x0))
    goto LAB_0e06e200;
    uVar4 = 2;
  }
  else if (*(char *)(iVar5 + 0x5d) == '\0') {
    if ((iVar6 == 0) || (pcVar7 = *(code **)(iVar6 + 0xf), pcVar7 == (code *)0x0))
    goto LAB_0e06e200;
    uVar4 = 4;
  }
  else {
    if (((iVar6 == 0) || (*(int *)(iVar6 + 0xf) == 0)) ||
       (iVar5 = (**(code **)(iVar6 + 7))(), iVar5 == 5)) goto LAB_0e06e200;
    uVar4 = 5;
    pcVar7 = *(code **)(*(int *)(iVar2 + 4) + 0xf);
  }
  (*pcVar7)(uVar4);
LAB_0e06e200:
  FUN_0e07381c(8,0xff);
  FUN_0e070254(0xd);
  puVar3 = DAT_0e06e248;
  *(undefined1 *)((int)DAT_0e06e248 + 9) = 1;
  *puVar3 = 0;
  *(undefined2 *)(puVar3 + 1) = 0;
  *(undefined1 *)((int)puVar3 + 7) = 1;
  return;
}

