
void FUN_0e06e5a0(char *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  char cVar1;
  undefined4 *puVar2;
  int iVar3;
  
  if (param_1 != (char *)0x0) {
    iVar3 = (uint)*(byte *)(DAT_0e06e5d8 + 4) * 0xe9 + DAT_0e06e5d8;
    cVar1 = *param_1;
    *(bool *)(iVar3 + 0x5a) = cVar1 != '\0';
    FUN_0e0737f4(8,0xff,cVar1 != '\0',iVar3,param_4);
    FUN_0e07022c(0x23);
    puVar2 = DAT_0e06e5dc;
    *(undefined1 *)((int)DAT_0e06e5dc + 9) = 1;
    *puVar2 = 0;
    *(undefined2 *)(puVar2 + 1) = 0;
    *(undefined1 *)((int)puVar2 + 7) = 1;
  }
  return;
}

